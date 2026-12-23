"""Ulangi eksperimen batch dari foto asli dan tulis tabel serta grid."""

import argparse
import hashlib
import math
from pathlib import Path
import random
import shutil
from tempfile import TemporaryDirectory
from time import perf_counter
from urllib.request import urlopen

import cv2
import lpips
import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFont, ImageOps
from skimage.metrics import peak_signal_noise_ratio, structural_similarity
import torch

ROOT = Path(__file__).resolve().parent
RAW = ROOT / 'data/raw'
DEFAULT_OUTPUT = ROOT / 'results/batch'
WEIGHTS = ROOT / 'models/big-lama.pt'
SEED = 42
MODEL_URL = 'https://github.com/Sanster/models/releases/download/add_big_lama/big-lama.pt'
MODEL_MD5 = 'e3aa4aaa15225a33ec84f9f4bc47e500'
MASK_PERCENTS = (10, 25, 40)
MAX_SIDE = 768
RADIUS = 3
CPU_THREADS = 4

SCENES = {
    'paving': ('Paving blok', '20261216_102831.jpg', None),
    'rumput': ('Rumput', '20261216_102902.jpg', None),
    'bata': ('Dinding bata', '20261216_103011.jpg', None),
    'trotoar': ('Tepi trotoar', '20261216_103143.jpg', (255, 356)),
    'pagar': ('Pagar berjeruji', '20261216_103241.jpg', None),
    'dinding': ('Dinding polos', '20261216_103337.jpg', None),
    'batik': ('Motif sarung', '20261216_103842.jpg', (309, 305)),
    'ubin': ('Lantai ubin', '20261216_104307.jpg', (299, 428)),
    'plafon': ('Sudut plafon', '20261216_104537.jpg', None),
    'tangga': ('Tangga', '20261220_072043.jpg', None),
}

METHODS = {
    'Telea': 'telea.png',
    'Navier-Stokes': 'navier_stokes.png',
    'LaMa': 'lama.png',
}


def load_image(path, max_side):
    with Image.open(path) as original:
        image = ImageOps.exif_transpose(original).convert('RGB')
    image.thumbnail((max_side, max_side), Image.Resampling.LANCZOS)
    return np.asarray(image)


def square_mask(height, width, percent, center):
    side = 2 * int(math.sqrt(percent / 100 * height * width) / 2) + 1
    cx, cy = center
    x0, y0 = cx - side // 2, cy - side // 2
    if x0 < 0 or y0 < 0 or x0 + side > width or y0 + side > height:
        raise ValueError(f'Mask {percent}% tidak muat pada pusat {center} di citra {width} × {height}.')
    mask = np.zeros((height, width), dtype=np.uint8)
    mask[y0:y0 + side, x0:x0 + side] = 255
    return mask, side


def check_model(path):
    checksum = hashlib.md5()
    with path.open('rb') as model_file:
        for chunk in iter(lambda: model_file.read(1024 * 1024), b''):
            checksum.update(chunk)
    if checksum.hexdigest() != MODEL_MD5:
        raise ValueError(f'Checksum bobot Big-LaMa tidak cocok: {path}')


def get_model(path):
    if path.is_file():
        check_model(path)
        return path

    path.parent.mkdir(parents=True, exist_ok=True)
    print('Mengunduh bobot Big-LaMa dari GitHub...', flush=True)
    with TemporaryDirectory(dir=path.parent) as directory:
        partial = Path(directory) / path.name
        with urlopen(MODEL_URL, timeout=60) as response, partial.open('wb') as destination:
            shutil.copyfileobj(response, destination)
        check_model(partial)
        partial.replace(path)
    return path


def run_lama(image, mask, model, device):
    if device.type == 'cuda':
        torch.cuda.synchronize()
    start = perf_counter()

    height, width = mask.shape
    pad = ((0, (-height) % 8), (0, (-width) % 8))
    # Nolkan piksel yang hilang sebelum diberikan ke model.
    visible = np.where(mask[:, :, None] > 0, 0, image)
    padded_image = np.pad(visible, (*pad, (0, 0)), mode='symmetric')
    padded_mask = np.pad(mask > 0, pad, mode='symmetric')
    image_tensor = torch.from_numpy(padded_image).permute(2, 0, 1)[None]
    image_tensor = image_tensor.to(device=device, dtype=torch.float32) / 255
    mask_tensor = torch.from_numpy(padded_mask)[None, None]
    mask_tensor = mask_tensor.to(device=device, dtype=torch.float32)

    with torch.inference_mode():
        predicted = model(image_tensor, mask_tensor)[0, :, :height, :width]
        predicted = predicted.permute(1, 2, 0).clamp(0, 1).cpu().numpy()

    # Salin hanya area isian agar piksel di luar mask tetap persis sama.
    output = image.copy()
    missing = mask > 0
    output[missing] = np.rint(predicted[missing] * 255).astype(np.uint8)
    return output, perf_counter() - start


def save_comparison(rows, path):
    columns = ('Acuan', 'Input', 'Telea', 'Navier-Stokes', 'LaMa')
    first_column_x = 70
    column_step = 235
    grid_width = first_column_x + len(columns) * column_step + 4
    grid = Image.new('RGB', (grid_width, 1000), '#f2f2f2')
    draw = ImageDraw.Draw(grid)
    font = ImageFont.load_default(size=18)
    for col, name in enumerate(columns):
        draw.text((first_column_x + col * column_step, 15), name, fill='#202020', font=font)

    for row, (percent, images) in enumerate(rows):
        top = 47 + row * 316
        draw.text((11, top + 140), f'{percent}%', fill='#202020', font=font)
        for col, pixels in enumerate(images):
            preview = Image.fromarray(pixels)
            preview.thumbnail((222, 295), Image.Resampling.LANCZOS)
            left = first_column_x + col * column_step + (222 - preview.width) // 2
            grid.paste(preview, (left, top))
    grid.save(path)
    return grid


def score_outputs(reference, outputs, lpips_model, device):
    def to_tensor(images):
        channels_first = np.ascontiguousarray(images.transpose(0, 3, 1, 2))
        return torch.from_numpy(channels_first).to(device, dtype=torch.float32) / 127.5 - 1

    with torch.inference_mode():
        result_tensor = to_tensor(np.stack(outputs))
        reference_tensor = to_tensor(reference[None]).expand_as(result_tensor)
        distances = lpips_model(reference_tensor, result_tensor).flatten().cpu().tolist()

    return [
        (
            peak_signal_noise_ratio(reference, result, data_range=255),
            structural_similarity(reference, result, channel_axis=2, data_range=255),
            distance,
        )
        for result, distance in zip(outputs, distances, strict=True)
    ]


def run_photo(key, output_root, lama_model, lpips_model, device):
    label, filename, center = SCENES[key]
    reference = load_image(RAW / filename, MAX_SIDE)
    height, width = reference.shape[:2]
    if center is None:
        center = ((width - 1) // 2, (height - 1) // 2)
    destination = output_root / key
    destination.mkdir(parents=True, exist_ok=True)
    Image.fromarray(reference).save(destination / 'acuan.png')

    records = []
    grid_rows = []
    previous = np.zeros((height, width), dtype=bool)
    for percent in MASK_PERCENTS:
        mask, side = square_mask(height, width, percent, center)
        missing = mask > 0
        assert np.all(missing[previous]) and np.count_nonzero(missing) == side ** 2
        previous = missing
        observed = reference.copy()
        observed[missing] = 255
        folder = destination / str(percent)
        folder.mkdir(exist_ok=True)
        Image.fromarray(mask).save(folder / 'mask.png')
        Image.fromarray(observed).save(folder / 'input.png')

        outputs, elapsed = [], []
        for method in (cv2.INPAINT_TELEA, cv2.INPAINT_NS):
            start = perf_counter()
            outputs.append(cv2.inpaint(observed, mask, RADIUS, method))
            elapsed.append(perf_counter() - start)

        prediction, seconds = run_lama(reference, mask, lama_model, device)
        outputs.append(prediction)
        elapsed.append(seconds)
        assert all(np.array_equal(result[~missing], reference[~missing]) for result in outputs)

        cx, cy = center
        area = np.s_[cy - side // 2:cy + side // 2 + 1, cx - side // 2:cx + side // 2 + 1]
        mask_scores = score_outputs(reference[area], [result[area] for result in outputs], lpips_model, device)
        full_scores = score_outputs(reference, outputs, lpips_model, device)
        for index, (method, output_name) in enumerate(METHODS.items()):
            Image.fromarray(outputs[index]).save(folder / output_name)
            records.append({
                'foto': label, 'file': filename, 'mask_persen': percent,
                'mask_aktual_persen': 100 * missing.mean(), 'sisi_mask_px': side,
                'pusat_x': cx, 'pusat_y': cy, 'lebar': width, 'tinggi': height,
                'metode': method, 'detik': elapsed[index],
                'perangkat': str(device) if method == 'LaMa' else 'cpu',
                'psnr_mask_db': mask_scores[index][0],
                'ssim_mask': mask_scores[index][1], 'lpips_mask': mask_scores[index][2],
                'psnr_penuh_db': full_scores[index][0],
                'ssim_penuh': full_scores[index][1], 'lpips_penuh': full_scores[index][2],
            })
        grid_rows.append((percent, (reference, observed, *outputs)))

    save_comparison(grid_rows, destination / 'perbandingan.png')
    print(f'{label}: {len(records)} hasil', flush=True)
    return records


def main():
    parser = argparse.ArgumentParser(
        description='Ulangi eksperimen inpainting pada 10 foto utama.'
    )
    parser.add_argument('--device', choices=('cpu', 'cuda'), default='cpu',
                        help='Perangkat LaMa dan LPIPS. Default mengikuti batch final di CPU.')
    parser.add_argument('--output', type=Path, default=DEFAULT_OUTPUT,
                        help='Folder untuk PNG dan tabel CSV.')
    args = parser.parse_args()

    missing_files = [filename for _, filename, _ in SCENES.values() if not (RAW / filename).is_file()]
    if missing_files:
        parser.error(f'Foto utama belum tersedia di {RAW}: {", ".join(missing_files)}')
    if args.device == 'cuda' and not torch.cuda.is_available():
        parser.error('CUDA tidak tersedia. Pakai --device cpu.')

    random.seed(SEED)
    np.random.seed(SEED)
    torch.manual_seed(SEED)
    torch.set_num_threads(CPU_THREADS)
    cv2.setNumThreads(CPU_THREADS)

    device = torch.device(args.device)
    torch.hub.set_dir(str(ROOT / 'models/torch/hub'))
    lama_model = torch.jit.load(str(get_model(WEIGHTS)), map_location=device).eval()
    lpips_model = lpips.LPIPS(net='squeeze', version='0.1', verbose=False).to(device).eval()

    warm_image = load_image(RAW / SCENES['paving'][1], MAX_SIDE)
    height, width = warm_image.shape[:2]
    center = ((width - 1) // 2, (height - 1) // 2)
    warm_mask, _ = square_mask(height, width, 10, center)
    run_lama(warm_image, warm_mask, lama_model, device)
    print(f'Mulai eksperimen. LaMa dan LPIPS: {device}. OpenCV: CPU.', flush=True)

    records = []
    for key in SCENES:
        records.extend(run_photo(key, args.output, lama_model, lpips_model, device))

    metrics = pd.DataFrame(records)
    assert len(metrics) == 90
    assert not metrics.duplicated(subset=['file', 'mask_persen', 'metode']).any()
    assert (metrics.groupby('file')[['pusat_x', 'pusat_y']].nunique() == 1).all().all()
    summary = metrics.groupby(['mask_persen', 'metode'], sort=False).agg(
        jumlah_hasil=('file', 'size'),
        psnr_mask_db=('psnr_mask_db', 'mean'),
        ssim_mask=('ssim_mask', 'mean'),
        lpips_mask=('lpips_mask', 'mean'),
        psnr_penuh_db=('psnr_penuh_db', 'mean'),
        ssim_penuh=('ssim_penuh', 'mean'),
        lpips_penuh=('lpips_penuh', 'mean'),
        median_detik=('detik', 'median'),
    ).reset_index()
    metrics.to_csv(args.output / 'metrics_10_foto.csv', index=False)
    summary.to_csv(args.output / 'ringkasan_metrik.csv', index=False)
    print(f'Selesai: {len(metrics)} hasil, {len(SCENES)} grid, dan 2 tabel CSV di {args.output.resolve()}.')


if __name__ == '__main__':
    main()
