# Hipotesis Eksperimen Inpainting

**Tugas:** CPMK 4 Visi Komputer  
**Nama:** Muhammad Dayyan Ghazanfar Latief
**Penugasan NRP:** 036 · Track I (Inpainting)  
**Tanggal penyusunan:** 16 Desember 2026  
**Metode:** Telea, LaMa pretrained, dan Navier–Stokes

## Tujuan

Saya ingin mengetahui bagaimana ukuran area yang hilang memengaruhi kualitas dan waktu proses ketiga metode. Saya akan menguji mask persegi dengan luas 10%, 25%, dan 40% dari luas foto. Rumput dan bata menjadi kasus utama untuk tekstur, sedangkan pagar menjadi kasus utama untuk mask besar yang memotong struktur. Foto tangga akan ditambahkan saat tersedia.

## Hipotesis sebelum eksperimen

### H1 — LaMa lebih unggul pada mask besar yang memotong struktur

Saya memprediksi LaMa mendapat SSIM lebih tinggi dan LPIPS lebih rendah daripada Telea dan Navier–Stokes saat mask 40% menutupi sebagian jeruji pagar atau garis anak tangga. Bagian tengah mask cukup jauh dari tepinya, jadi saya perkirakan dua metode klasik lebih sulit menyambung garis panjang. LaMa bisa memanfaatkan konteks gambar yang lebih luas.

Saya akan pakai mask yang sama untuk ketiga metode dan membandingkan SSIM serta LPIPS di area mask dengan foto asli sebagai acuan. Saya juga akan memperbesar hasilnya untuk melihat apakah garisnya putus, bergeser, atau berubah tebal.

### H2 — Selisih kualitas antara metode lebih kecil pada mask 10%

Pada foto rumput dan bata, saya memprediksi selisih SSIM antara LaMa dan masing-masing metode klasik lebih kecil pada mask 10% dibandingkan pada mask 40%. Saat area yang ditutup lebih kecil, tekstur yang masih terlihat lebih dekat ke bagian yang perlu diisi.

Saya akan pakai pusat mask yang sama untuk kedua ukuran, lalu membandingkan selisih SSIM di area mask. Saya juga akan melihat apakah rumput masih tampak alami dan garis semen antar bata tetap menyambung.

### H3 — Metode klasik lebih cepat daripada LaMa

Saya memprediksi Telea dan Navier–Stokes lebih cepat daripada LaMa karena LaMa harus menjalankan jaringan saraf untuk setiap input.

Saya akan mengukur waktu proses tiap foto dengan perangkat dan resolusi yang sama untuk ketiga metode, lalu membandingkan median waktunya. Untuk LaMa, pengukuran dimulai setelah bobot model siap.
