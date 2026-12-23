# Deklarasi Penggunaan AI

**Muhammad Dayyan Ghazanfar Latief · NRP 5054241036**

Saya menggunakan ChatGPT dan Codex selama pengerjaan CPMK 4. Bantuan mencakup penjelasan tugas, draf kode, pembacaan hasil eksperimen, dan penyusunan materi laporan. Foto utama dan frame pendamping saya potret sendiri. Penilaian subjektif berasal dari jawaban responden Google Forms.

## Penugasan dan hipotesis

- **Prompt utama.** Pahami tugas CPMK4, lalu bantu tentukan susun rencana eksperimen.
- **Bantuan ChatGPT.** Menafsirkan penugasan NRP, menyusun hipotesis.md, dan membuat contoh framing. [Hipotesis awal](HIPOTESIS.md)
- **Keputusan saya.** Saya memakai foto hasil pemotretan sendiri untuk eksperimen dan menyimpan hipotesis sebelum uji pagar.

## Implementasi batch

- **Prompt utama.** Bantu pengujian pagar dengan mask 10%, 25%, dan 40%, lalu jalankan batch 10 foto dengan tiga metode dan tampilkan metrik serta grid.
- **Bantuan ChatGPT dan Codex.** Membuat fungsi mask, inferensi, pengukuran metrik, dan grid. [Uji awal](notebooks/eksperimen_awal) · [Batch akhir](notebooks/Inpainting_5054241036.ipynb) · [Skrip reproduksi](run_all.py)
- **Keputusan saya.** Saya meminta uji awal dipisahkan per foto agar hasilnya mudah dibandingkan dan menambahkan tangga setelah dipotret. Validasi kode memeriksa kombinasi foto, mask, dan metode serta kesamaan piksel di luar mask.

## Ablation dan analisis hasil

- **Prompt utama.** Tolong bantu membandingkan radius Telea 1, 3, 5, dan 7. Uji H1–H3 dan tampilkan gambar acuan, hasil, dan zoom untuk tiga kasus gagal.
- **Bantuan ChatGPT dan Codex.** Menyusun tabel, grafik radius, dan draf penjelasan berdasarkan output eksperimen. [Ablation](notebooks/Ablation_Radius_Telea.ipynb) · [Hipotesis](notebooks/Analisis_Hipotesis.ipynb) · [Kasus gagal](notebooks/Analisis_Kasus_Gagal.ipynb)
- **Koreksi saya.** Saya mengoreksi analisis memakai koordinat zoom yang sama pada acuan dan hasil. Perbaikan yang belum diuji dicatat sebagai usulan.

## Contoh hasil bantuan AI yang perlu dikoreksi

Pada implementasi grid awal, keluaran hanya menampilkan masukan bermask, Telea, Navier–Stokes, dan LaMa. Foto acuan tersedia sebagai `acuan.png` di file lain. Kekurangan ini ditemukan saat mencocokkan fungsi `save_comparison()` dan grid hasil dengan ketentuan dosen yang meminta acuan ditampilkan berdampingan. Grid batch kemudian ditambah kolom **Acuan** di sebelah **Input**, sehingga kontinuitas garis dan detail tekstur bisa langsung dibandingkan dengan foto utuh.
