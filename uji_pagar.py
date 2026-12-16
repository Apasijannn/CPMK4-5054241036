import argparse
import hashlib
import math
from pathlib import Path
from time import perf_counter
from urllib.request import urlretrieve

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps


MODEL_URL = 'https://github.com/Sanster/models/releases/download/add_big_lama/big-lama.pt'
MODEL_MD5 = 'e3aa4aaa15225a33ec84f9f4bc47e500'


def load_image(path, max_side):
    with Image.open(path) as original:
        image = ImageOps.exif_transpose(original).convert('RGB')
    image.thumbnail((max_side, max_side), Image.Resampling.LANCZOS)
    return np.asarray(image)


def square_mask(height, width, percent):
    target_side = math.sqrt(percent / 100 * height * width)
    if target_side > min(height, width):
        raise ValueError(f'Rasio aspek foto ini tidak muat untuk mask persegi {percent}%.')

    # Sisi ganjil memastikan pusatnya jatuh pada piksel yang sama untuk semua rasio.
    side = 2 * int(target_side / 2) + 1
    if side > min(height, width):
        side -= 2

    x = (width - side) // 2
    y = (height - side) // 2
    mask = np.zeros((height, width), dtype=np.uint8)
    mask[y:y + side, x:x + side] = 255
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
    partial = path.with_suffix(path.suffix + '.part')
    print('Mengunduh bobot Big-LaMa dari GitHub...', flush=True)
    try:
        urlretrieve(MODEL_URL, partial)
        check_model(partial)
        partial.replace(path)
    finally:
        partial.unlink(missing_ok=True)
    return path


def run_lama(image, mask, model_path):
    import torch

    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    model = torch.jit.load(str(get_model(model_path)), map_location=device).eval()
    if device == 'cuda':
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
    return output, perf_counter() - start, device


def save_grid(panels, path):
    tile_width, tile_height = 290, 400
    grid = Image.new('RGB', (3 * tile_width, 2 * tile_height), '#e9e9e9')
    draw = ImageDraw.Draw(grid)
    font = ImageFont.load_default(size=17)
    for index, (label, pixels) in enumerate(panels):
        x = index % 3 * tile_width
        y = index // 3 * tile_height
        tile = Image.fromarray(pixels)
        tile.thumbnail((tile_width - 20, tile_height - 48), Image.Resampling.LANCZOS)
        draw.text((x + 10, y + 9), label, fill='#222222', font=font)
        grid.paste(tile, (x + (tile_width - tile.width) // 2, y + 36))
    grid.save(path)


def main():
    parser = argparse.ArgumentParser(description='Uji inpainting dengan mask persegi di tengah foto.')
    parser.add_argument('--image', type=Path, default=Path('data/raw/20261216_103241.jpg'))
    parser.add_argument('--output', type=Path)
    parser.add_argument('--mask-percent', type=int, choices=(10, 25, 40), default=40)
    parser.add_argument('--weights', type=Path, default=Path('models/big-lama.pt'))
    parser.add_argument('--max-side', type=int, default=768)
    parser.add_argument('--radius', type=float, default=3.0)
    parser.add_argument('--classical-only', action='store_true')
    args = parser.parse_args()
    if args.max_side < 8 or not math.isfinite(args.radius) or args.radius <= 0:
        parser.error('--max-side minimal 8 dan --radius harus positif.')
    if not args.image.is_file():
        parser.error(f'Foto tidak ditemukan: {args.image}')
    if args.output is None:
        args.output = Path(f'results/pagar_{args.mask_percent}')

    image = load_image(args.image, args.max_side)
    height, width = image.shape[:2]
    mask, side = square_mask(height, width, args.mask_percent)
    observed = image.copy()
    observed[mask > 0] = 255
    args.output.mkdir(parents=True, exist_ok=True)
    Image.fromarray(mask).save(args.output / 'mask.png')
    panels = [('Foto acuan', image), (f'Input dengan mask {args.mask_percent}%', observed)]
    Image.fromarray(image).save(args.output / 'acuan.png')
    Image.fromarray(observed).save(args.output / 'input.png')
    print(f'Citra {width} x {height}, mask {side} x {side} ({side**2 / (height * width):.2%})')

    for label, filename, method in [
        ('Telea', 'telea.png', cv2.INPAINT_TELEA),
        ('Navier-Stokes', 'navier_stokes.png', cv2.INPAINT_NS),
    ]:
        start = perf_counter()
        output = cv2.inpaint(observed, mask, args.radius, method)
        elapsed = perf_counter() - start
        Image.fromarray(output).save(args.output / filename)
        panels.append((label, output))
        print(f'{label}: {elapsed:.3f} detik (cpu)', flush=True)

    if args.classical_only:
        save_grid(panels, args.output / 'perbandingan_klasik.png')
    else:
        try:
            output, elapsed, device = run_lama(image, mask, args.weights)
        except (OSError, ValueError) as error:
            save_grid(panels, args.output / 'perbandingan_klasik.png')
            parser.exit(1, f'LaMa tidak dapat dijalankan: {error}\nGrid dua metode klasik sudah disimpan.\n')
        Image.fromarray(output).save(args.output / 'lama.png')
        panels.append(('LaMa', output))
        save_grid(panels, args.output / 'perbandingan.png')
        print(f'LaMa: {elapsed:.3f} detik ({device})', flush=True)

    print(f'Hasil disimpan di {args.output.resolve()}')


if __name__ == '__main__':
    main()
