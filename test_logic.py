import unittest
from datetime import date, datetime

import logic as lg


def data_uji():
    d = lg.buat_data_kosong()
    lg.tambah_mahasiswa(d, "0110226001", "Andi")
    lg.tambah_mahasiswa(d, "0110226002", "Budi")
    # 25 Nov 2026 adalah hari Rabu
    lg.kelola_jadwal(d, "tambah", matkul={
        "kode": "DDP", "nama": "Dasar Pemrograman", "hari": "Rabu",
        "jam_mulai": "08:00", "durasi_menit": 100, "toleransi_menit": 10,
        "peserta": []})
    return d


class TesLogika(unittest.TestCase):
    def test_hitung_keterlambatan(self):
        f = lg.hitung_keterlambatan
        self.assertEqual(f("08:00", datetime(2026, 11, 25, 7, 50), 10), (lg.STATUS_TEPAT, 0))
        self.assertEqual(f("08:00", datetime(2026, 11, 25, 8, 10), 10), (lg.STATUS_TEPAT, 0))
        self.assertEqual(f("08:00", datetime(2026, 11, 25, 8, 10, 1), 10), (lg.STATUS_TERLAMBAT, 10))
        self.assertEqual(f("08:00", datetime(2026, 11, 25, 8, 25), 10), (lg.STATUS_TERLAMBAT, 25))

    def test_absensi_dan_aturan(self):
        d = data_uji()
        ok, _, rec = lg.catat_absensi(d, "0110226001", "DDP", datetime(2026, 11, 25, 8, 20))
        self.assertTrue(ok)
        self.assertEqual((rec["status"], rec["menit_terlambat"]), (lg.STATUS_TERLAMBAT, 20))
        self.assertFalse(lg.catat_absensi(d, "0110226001", "DDP", datetime(2026, 11, 25, 8, 30))[0])
        self.assertFalse(lg.catat_absensi(d, "0110226002", "DDP", datetime(2026, 11, 25, 7, 0))[0])
        self.assertFalse(lg.catat_absensi(d, "0110226002", "DDP", datetime(2026, 11, 25, 10, 0))[0])
        self.assertFalse(lg.catat_absensi(d, "0110226002", "DDP", datetime(2026, 11, 26, 8, 0))[0])
        self.assertFalse(lg.catat_absensi(d, "999999", "DDP", datetime(2026, 11, 25, 8, 0))[0])

    def test_rekap(self):
        d = data_uji()
        lg.catat_absensi(d, "0110226001", "DDP", datetime(2026, 11, 25, 8, 0))
        sebelum = lg.buat_rekap(d, date(2026, 11, 25), None, datetime(2026, 11, 25, 9, 0))
        self.assertEqual(lg.ringkas_rekap(sebelum)[lg.STATUS_BELUM], 1)
        setelah = lg.buat_rekap(d, date(2026, 11, 25), None, datetime(2026, 11, 25, 11, 0))
        r = lg.ringkas_rekap(setelah)
        self.assertEqual((r[lg.STATUS_TEPAT], r[lg.STATUS_TIDAK_HADIR]), (1, 1))

    def test_validasi(self):
        d = data_uji()
        self.assertTrue(lg.tambah_mahasiswa(d, "abc", "X"))
        self.assertTrue(lg.tambah_mahasiswa(d, "0110226001", "Dobel"))
        self.assertTrue(lg.kelola_jadwal(d, "tambah", matkul={
            "kode": "X", "nama": "X1", "hari": "Rabu", "jam_mulai": "25:00",
            "durasi_menit": 100, "toleransi_menit": 10}))

    def test_data_awal_di_memori(self):
        d = lg.buat_data_awal()
        self.assertEqual(set(d), {"mahasiswa", "matkul", "absensi", "pengaturan"})
        self.assertNotIn("pengguna", d)  # tidak ada akun/kata sandi
        self.assertEqual(len(d["mahasiswa"]), len(lg.DATA_MAHASISWA_CONTOH))
        self.assertTrue(d["matkul"])
        self.assertEqual(d["absensi"], [])
        # Setiap pemanggilan menghasilkan salinan baru (tidak saling memengaruhi)
        d["matkul"][0]["peserta"].append("x")
        self.assertEqual(lg.buat_data_awal()["matkul"][0]["peserta"], [])
        # Dengan waktu: ada mata kuliah yang berlangsung hari itu
        w = datetime(2026, 11, 25, 10, 0)
        self.assertTrue(lg.jadwal_hari_ini(lg.buat_data_awal(w), w.date()))
        for nama in ("simpan_data", "muat_data", "autentikasi", "ganti_sandi"):
            self.assertFalse(hasattr(lg, nama))

    def test_kelola_dan_statistik(self):
        d = data_uji()
        lg.catat_absensi(d, "0110226001", "DDP", datetime(2026, 11, 25, 8, 15))
        s = lg.rekap_mahasiswa(d, "0110226001")
        self.assertEqual((s["Total Absen"], s[lg.STATUS_TERLAMBAT],
                          s["Total Menit Terlambat"]), (1, 1, 15))
        mon = lg.monitoring_mahasiswa(d)
        self.assertEqual(mon[0]["NIM"], "0110226001")
        lg.hapus_mahasiswa(d, "0110226001")
        self.assertIsNone(lg.cari_mahasiswa(d, "0110226001"))
        self.assertEqual(d["absensi"], [])
        lg.kelola_jadwal(d, "hapus", kode="DDP")
        self.assertEqual(d["matkul"], [])


if __name__ == "__main__":
    unittest.main()
