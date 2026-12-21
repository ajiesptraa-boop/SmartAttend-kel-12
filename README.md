# SmartAttend

Aplikasi absensi dan monitoring keterlambatan mahasiswa berbasis Python + Streamlit
(Proyek Akhir Dasar-Dasar Pemrograman, STT Terpadu Nurul Fikri, Kelompok XII – TI02).

## Menjalankan

```bash
pip install -r requirements.txt
streamlit run app.py
```

Uji logika: `python -m unittest test_logic -v`

## Masuk aplikasi (tanpa login)

Tidak ada username maupun kata sandi. Di halaman awal cukup pilih peran:

| Peran     | Dashboard                                                        |
|-----------|------------------------------------------------------------------|
| Mahasiswa | Absensi mata kuliah hari ini, statistik & riwayat kehadiran (pilih nama/NIM di sidebar) |
| Dosen     | Dashboard rekap kehadiran, statistik, monitoring keterlambatan   |
| Admin     | Dashboard + Kelola Data (mahasiswa, mata kuliah & jadwal, pengaturan) |

Tombol **Keluar / ganti peran** di sidebar kembali ke halaman pemilihan peran.

## Cara kerja

- Admin mengisi mahasiswa, mata kuliah, hari, jam mulai, durasi, toleransi, dan peserta.
- Mahasiswa memilih nama/NIM, memilih mata kuliah hari ini, lalu menekan **Absen sekarang**.
  Absensi dibuka 15 menit sebelum kuliah dan ditutup saat kuliah selesai.
- Status: **Tepat Waktu** jika absen paling lambat jam mulai + toleransi; selain itu
  **Terlambat** dengan jumlah menit dihitung sejak jam mulai.
- Rekap menandai **Tidak Hadir** bagi yang tidak absen setelah kuliah selesai
  (sebelumnya **Belum Absen**).
- Waktu memakai WIB. Menu Pengaturan punya *waktu simulasi* untuk demo/pengujian.
- Data awal sudah berisi 84 mahasiswa contoh dan dua mata kuliah yang berlangsung
  hari ini, sehingga absensi bisa langsung dicoba.

## Penyimpanan data

Aplikasi **tidak memakai database** dan **tidak menulis file** apa pun. Semua data
(mahasiswa, mata kuliah, jadwal, absensi, pengaturan) disimpan sebagai dictionary
dan list Python di `st.session_state` selama aplikasi berjalan. Data kembali ke data
awal ketika aplikasi/halaman dimulai ulang, atau lewat Admin → Pengaturan →
**Kembalikan ke data awal**.

## Struktur

| File | Isi |
|------|-----|
| `logic.py` | class `Mahasiswa`, `MataKuliah`, `Absensi`; data awal in-memory; `kelola_jadwal()`, `hitung_keterlambatan()`, `validasi_data()`, `buat_rekap()` |
| `app.py` | tampilan Streamlit (pemilihan peran, absensi, dashboard, kelola data) |
| `ui.py` | tema dan komponen tampilan (CSS, kartu statistik, kartu peran, tabel berwarna) |
| `.streamlit/config.toml` | pengaturan tema warna Streamlit |
| `test_logic.py` | unit test logika |
# SmartAttend-kel-12
