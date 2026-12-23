# Image Inpainting

**CPMK 4 Visi Komputer · Track I**  
Muhammad Dayyan Ghazanfar Latief · NRP 5054241036

Perbandingan Telea, Navier–Stokes, dan Big-LaMa untuk mengisi bagian yang hilang pada foto pribadi.

[Cara menjalankan](#cara-menjalankan) · [Penugasan NRP](#penugasan-nrp) · [Izin foto dan dataset](#izin-foto-dan-dataset) · [Hasil utama](#hasil-utama) · [Notebook dan demo](#notebook-dan-demo)

## Cara menjalankan

Gunakan Python 3.10 dari folder utama repo. Contoh berikut memakai PowerShell.

```powershell
py -3.10 -m venv .venv
& .\.venv\Scripts\python.exe -m pip install -r requirements.txt
& .\.venv\Scripts\python.exe run_all.py
```

Di lingkungan Python yang dependensinya sudah terpasang, cukup jalankan `python run_all.py`. Eksekusi pertama membutuhkan internet untuk mengunduh bobot Big-LaMa dan SqueezeNet. Bobot dan cache disimpan di `models/`.

CPU dipakai secara default. Opsi `--device cuda` memakai GPU untuk Big-LaMa dan LPIPS, sementara OpenCV tetap di CPU. Opsi `--output <folder>` mengubah lokasi penyimpanan.

| Keluaran | Lokasi default |
| --- | --- |
| 90 baris metrik lengkap | `results/batch/metrics_10_foto.csv` |
| Ringkasan per metode dan ukuran mask | `results/batch/ringkasan_metrik.csv` |
| Foto acuan, input, mask, hasil tiap metode, dan grid | `results/batch/<objek>/` |

## Penugasan NRP

Penugasan berasal dari tiga digit terakhir NRP `036` dan dibaca dari kanan.

| Digit | Ketentuan |
| --- | --- |
| **D1 = 6** | Track I, Image Inpainting. Baseline klasik Telea dan baseline deep learning LaMa pretrained. |
| **D2 = 3** | `3 mod 3 = 0`, sehingga metode ketiga adalah Navier–Stokes. |
| **D3 = 0** | `0 mod 3 = 0`, sehingga luas mask persegi adalah **10%, 25%, dan 40%** dari luas foto. |

### Pengaturan eksperimen

- **Citra dan mask.** Terapkan orientasi EXIF, lalu perkecil foto hingga sisi terpanjang maksimal 768 px. Pusat mask tetap per foto, dan tiap metode menerima mask yang sama.
- **Parameter.** Telea dan Navier–Stokes memakai radius 3 px pada batch. LaMa memakai bobot Big-LaMa pretrained. Seed batch adalah 42.
- **Evaluasi.** Foto utuh menjadi acuan. PSNR, SSIM, dan LPIPS SqueezeNet v0.1 dihitung pada crop mask dan foto penuh. Waktu proses diukur setelah model siap dan tidak mencakup pengunduhan bobot atau penghitungan metrik.

## Izin foto dan dataset

Foto utama diambil sendiri dan tidak menampilkan orang yang dapat dikenali.

Dataset berisi 10 [foto utama](data/raw) dan 10 [foto pendamping NRP](data/raw/pendamping_nrp) dalam format JPEG asli dengan EXIF. Foto pendamping memperlihatkan NRP dan tanggal di lokasi yang sama. Eksperimen hanya membaca daftar foto utama di [skrip batch](run_all.py).

Rumput, bata, dan motif sarung menguji tekstur. Pagar dan tangga menguji sambungan garis yang terpotong. Dinding polos memberi pembanding pada permukaan yang lebih seragam.

### Pasangan foto utama dan pendamping

| Objek | Foto utama | Frame pendamping |
| --- | --- | --- |
| Paving blok | `20261216_102831.jpg` | `20261216_102834.jpg` |
| Rumput | `20261216_102902.jpg` | `20261216_102904.jpg` |
| Dinding bata | `20261216_103011.jpg` | `20261216_103014.jpg` |
| Tepi trotoar | `20261216_103143.jpg` | `20261216_103148.jpg` |
| Pagar berjeruji | `20261216_103241.jpg` | `20261216_103245.jpg` |
| Dinding polos | `20261216_103337.jpg` | `20261216_103340.jpg` |
| Motif sarung | `20261216_103842.jpg` | `20261216_103847.jpg` |
| Lantai ubin | `20261216_104307.jpg` | `20261216_104308.jpg` |
| Sudut plafon | `20261216_104537.jpg` | `20261216_104557.jpg` |
| Tangga | `20261220_072043.jpg` | `20261220_072046.jpg` |

> **Catatan foto pendamping tangga.** Saya mengambil foto tangga pada **20 Desember 2026**. Saat mengambil foto pendamping, saya memakai kembali kertas NRP dari sesi pemotretan sebelumnya dan lupa memperbarui tanggalnya. Karena itu, kertas masih bertuliskan **16 Desember 2026**. EXIF pada kedua JPEG asli mencatat **20 Desember 2026**.

## Hasil utama

**10 foto** · **3 ukuran mask** · **3 metode** · **90 hasil**

![Perbandingan foto pagar pada mask 40%. LaMa menyambungkan jeruji pada area yang masih kabur pada hasil Telea dan Navier–Stokes.](docs/figures/pagar-mask-40.jpg)

*Pagar berjeruji, mask 40%. Kelima panel memakai foto dengan orientasi dan ukuran yang sama.*

| Evaluasi | Temuan |
| --- | --- |
| **H1 · Struktur pada mask 40%** | Pada pagar dan tangga, LaMa memperoleh SSIM lebih tinggi dan LPIPS lebih rendah daripada kedua metode klasik di area mask. |
| **H2 · Pengaruh ukuran mask** | Pada rumput dan bata, selisih SSIM antara LaMa dan setiap metode klasik lebih kecil pada mask 10% daripada pada mask 40%. |
| **H3 · Waktu proses** | Median waktu Telea dan Navier–Stokes lebih rendah daripada LaMa pada pengujian CPU. |
| **Ablation radius Telea** | Pada pagar, radius 3 px memberi SSIM tertinggi. Radius 1 px memberi PSNR dan LPIPS terbaik serta median waktu terendah. |
| **Survei visual** | Dari 100 pilihan oleh 10 responden, LaMa mendapat **94 suara**, Navier–Stokes **4**, dan Telea **2**. Rekap memuat hitungan agregat. |

Tabel lengkap dan grid semua foto tersedia di [notebook batch](notebooks/Inpainting_5054241036.ipynb). Perbandingan per hipotesis ada di [analisis H1–H3](notebooks/Analisis_Hipotesis.ipynb).

## Notebook dan demo

| Notebook | Isi |
| --- | --- |
| [Batch 10 foto](notebooks/Inpainting_5054241036.ipynb) | Implementasi, grid, dan metrik 90 hasil. |
| [Live demo](notebooks/Live_Demo_Inpainting.ipynb) | Perbandingan tiga metode pada foto dan mask baru. |
| [Ablation radius Telea](notebooks/Ablation_Radius_Telea.ipynb) | Radius 1, 3, 5, dan 7 px pada pagar dengan mask 25% yang sama. |
| [Analisis hipotesis](notebooks/Analisis_Hipotesis.ipynb) | Perbandingan H1–H3 berdasarkan tabel batch. |
| [Analisis kasus gagal](notebooks/Analisis_Kasus_Gagal.ipynb) | Pagar dengan Telea, rumput dengan Navier–Stokes, dan motif sarung dengan LaMa pada mask 40%. |
| [Analisis survei](notebooks/Analisis_Survei_Subjektif.ipynb) | Rekap 10 responden pada 10 soal A/B/C dengan urutan metode yang diacak per soal. |

Untuk menjalankan notebook secara lokal, buka JupyterLab dari folder utama repo.

```powershell
& .\.venv\Scripts\python.exe -m pip install jupyterlab matplotlib
& .\.venv\Scripts\python.exe -m jupyterlab
```

- **Demo dengan foto baru.** Atur `IMAGE_PATH`, `MASK_PATH`, `MASK_AREA`, dan `RADIUS` pada sel pengaturan. Mask harus sejajar dengan foto. Nilai `'putih'` atau `'hitam'` pada `MASK_AREA` menentukan area yang diisi.
- **Ulangi analisis.** Jalankan `run_all.py` dengan lokasi output default sebelum menjalankan ulang notebook hipotesis atau kasus gagal. Pasangan contoh untuk live demo dan ablation tersedia di [results/pagar_25](results/pagar_25).

[Hipotesis awal](HIPOTESIS.md) · [Logbook](LOGBOOK.md) · [Deklarasi penggunaan AI](AI_DECLARATION.md) · [Arsip eksperimen awal](notebooks/eksperimen_awal)

## Referensi metode

- [OpenCV · Image Inpainting](https://docs.opencv.org/4.x/df/d3d/tutorial_py_inpainting.html)
- [Suvorov dkk. · Resolution-Robust Large Mask Inpainting With Fourier Convolutions](https://openaccess.thecvf.com/content/WACV2022/html/Suvorov_Resolution-Robust_Large_Mask_Inpainting_With_Fourier_Convolutions_WACV_2022_paper.html)
- [Zhang dkk. · The Unreasonable Effectiveness of Deep Features as a Perceptual Metric](https://openaccess.thecvf.com/content_cvpr_2018/html/Zhang_The_Unreasonable_Effectiveness_CVPR_2018_paper.html)
