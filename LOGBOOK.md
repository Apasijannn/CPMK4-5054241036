# Logbook CPMK 4 Visi Komputer

**Muhammad Dayyan Ghazanfar Latief · NRP 5054241036**

[README](README.md) · [Hipotesis awal](HIPOTESIS.md) · [Deklarasi penggunaan AI](AI_DECLARATION.md)

| Tanggal | Tahap | Bukti |
| --- | --- | --- |
| [16 Desember](#16-desember-2026) | Rancangan, pemotretan awal, dan uji per foto | [Notebook uji awal](notebooks/eksperimen_awal) |
| [20 Desember](#20-desember-2026) | Foto tangga melengkapi dataset | [Foto pendamping](data/raw/pendamping_nrp/20261220_072046.jpg) |
| [21 Desember](#21-desember-2026) | Batch 10 foto dan live demo | [Notebook batch](notebooks/Inpainting_5054241036.ipynb) |
| [23 Desember](#23-desember-2026) | Reproduksi, analisis, dan survei | [Skrip batch](run_all.py) |

Tanggal pemotretan mengikuti EXIF. Tanggal commit mengikuti Git dalam WIB. Analisis yang masih lokal dicatat pada tanggal pemeriksaan.

## 16 Desember 2026

| Kegiatan | Hasil dan keputusan | Bukti |
| --- | --- | --- |
| Menentukan penugasan | Track I ditetapkan dari NRP. Hipotesis dicatat sebelum uji pagar. | [Hipotesis awal](HIPOTESIS.md) · `27ee7b9` |
| Memotret dataset awal | Terkumpul sembilan foto utama dan sembilan foto pendamping NRP. | [Folder dataset](data/raw) |
| Menguji pagar | Mask 10%, 25%, dan 40% memakai pusat tetap untuk melihat apakah jeruji tetap tersambung. | `7ec8784`, `a1e26c1`, `2943527` |
| Memperluas uji ke rumput dan bata | Kedua foto dipakai untuk membandingkan pemulihan tekstur. Hasil uji awal diringkas dengan metrik. | [Notebook uji awal](notebooks/eksperimen_awal) · `f9d6631` |

## 20 Desember 2026

| Kegiatan | Hasil dan keputusan | Bukti |
| --- | --- | --- |
| Memotret tangga | Dataset lengkap menjadi **10 pasangan**. Tangga dipakai untuk menguji sambungan garis horizontal pada mask besar. | [Foto utama](data/raw/20261220_072043.jpg) · [Foto pendamping](data/raw/pendamping_nrp/20261220_072046.jpg) |
| Klarifikasi tanggal | Saya memakai kembali kertas NRP dari pemotretan **16 Desember 2026** dan lupa mengganti tanggal di kertas. | EXIF kedua JPEG asli mencatat **20 Desember 2026**. |

## 21 Desember 2026

| Kegiatan | Hasil dan keputusan | Bukti |
| --- | --- | --- |
| Menyimpan batch akhir | Grid dan metrik dari **90 hasil** dipakai untuk menguji H1–H3. | [Notebook batch](notebooks/Inpainting_5054241036.ipynb) · `a5fd150` |
| Menyiapkan demo | Notebook menerima foto dan mask baru. Radius OpenCV bisa diubah saat demo. | [Live demo](notebooks/Live_Demo_Inpainting.ipynb) · `d7790b9` |
| Menata berkas | Uji awal disimpan sebagai arsip. Foto pendamping ditempatkan di folder tersendiri. | `4c4ca94`, `5ba729d`, `709b3cd` |

## 23 Desember 2026

| Kegiatan | Hasil dan keputusan | Bukti |
| --- | --- | --- |
| Mengulang batch dari foto asli | Skrip mengunduh bobot jika diperlukan. Uji ulang menghasilkan **90 hasil, 10 grid, dan 2 CSV**. | [Skrip batch](run_all.py) · `aaa13bd` |
| Radius Telea | Pada pagar dengan mask 25%, radius 3 px memberi SSIM tertinggi. Radius 1 px unggul pada PSNR, LPIPS, dan median waktu. | [Ablation](notebooks/Ablation_Radius_Telea.ipynb) |
| Hipotesis | H1–H3 didukung pada kondisi pengujian. | [Analisis H1–H3](notebooks/Analisis_Hipotesis.ipynb) |
| Kasus gagal | Pagar dengan Telea, rumput dengan Navier–Stokes, dan motif sarung dengan LaMa. | [Analisis kasus gagal](notebooks/Analisis_Kasus_Gagal.ipynb) |
| Survei | Dari 100 pilihan, LaMa mendapat 94 suara, Navier–Stokes 4, dan Telea 2. | [Rekap survei](notebooks/Analisis_Survei_Subjektif.ipynb) |
| Merapikan repo | EXIF diperiksa pada 20 JPEG lokal, keluaran batch awal dipisahkan, dan foto acuan ditambahkan ke grid akhir. | [Dataset](data/raw) · [Grid akhir](docs/figures/pagar-mask-40.jpg) |

![Grid batch pagar pada mask 40%, dengan panel foto acuan, input bermask, Telea, Navier–Stokes, dan LaMa.](docs/figures/pagar-mask-40.jpg)

*Contoh grid akhir untuk pagar. Panel foto acuan memperlihatkan posisi dan lebar jeruji sebelum area tengah ditutup.*
