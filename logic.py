"""Logika inti SmartAttend.

Berisi class Mahasiswa, MataKuliah, Absensi serta fungsi kelola_jadwal(),
hitung_keterlambatan(), validasi_data(), dan buat_rekap(). Modul ini tidak
bergantung pada Streamlit sehingga mudah diuji.

Seluruh data (mahasiswa, mata kuliah/jadwal, absensi, pengaturan) disimpan
sementara di memori dalam bentuk dictionary dan list Python. Tidak ada
database maupun file penyimpanan permanen; data kembali ke data awal saat
aplikasi dimulai ulang.
"""
from dataclasses import asdict, dataclass, field
from datetime import date, datetime, time, timedelta, timezone

try:
    from zoneinfo import ZoneInfo

    ZONA = ZoneInfo("Asia/Jakarta")
    datetime.now(ZONA)
except Exception:  # tzdata tidak tersedia -> pakai UTC+7 tetap
    ZONA = timezone(timedelta(hours=7))

HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
PERAN = ["Mahasiswa", "Dosen", "Admin"]
STATUS_TEPAT = "Tepat Waktu"
STATUS_TERLAMBAT = "Terlambat"
STATUS_TIDAK_HADIR = "Tidak Hadir"
STATUS_BELUM = "Belum Absen"
BUKA_SEBELUM_MENIT = 15  # absensi dibuka 15 menit sebelum kuliah mulai

# Identitas tampilan untuk peran tanpa akun (tidak ada username/kata sandi)
NAMA_PERAN = {"Dosen": "Dosen Pengampu", "Admin": "Administrator"}


# --------------------------------------------------------------------------
# Class
# --------------------------------------------------------------------------
@dataclass
class Mahasiswa:
    nim: str
    nama: str

    def to_dict(self):
        return asdict(self)


@dataclass
class MataKuliah:
    kode: str
    nama: str
    hari: str
    jam_mulai: str  # "HH:MM"
    durasi_menit: int = 100
    toleransi_menit: int = 10
    peserta: list = field(default_factory=list)  # kosong = semua mahasiswa

    def to_dict(self):
        return asdict(self)

    @classmethod
    def dari_dict(cls, d):
        return cls(
            kode=d["kode"],
            nama=d["nama"],
            hari=d["hari"],
            jam_mulai=d["jam_mulai"],
            durasi_menit=int(d.get("durasi_menit", 100)),
            toleransi_menit=int(d.get("toleransi_menit", 10)),
            peserta=list(d.get("peserta", [])),
        )

    def mulai(self, tgl):
        return datetime.combine(tgl, parse_jam(self.jam_mulai))

    def selesai(self, tgl):
        return self.mulai(tgl) + timedelta(minutes=self.durasi_menit)


@dataclass
class Absensi:
    nim: str
    kode: str
    tanggal: str  # ISO "YYYY-MM-DD"
    waktu: str  # "HH:MM:SS"
    status: str
    menit_terlambat: int = 0

    def to_dict(self):
        return asdict(self)


# --------------------------------------------------------------------------
# Data sementara (in-memory)
# --------------------------------------------------------------------------
def buat_data_kosong():
    """Struktur data kosong (dictionary berisi list) tanpa isi apa pun."""
    return {
        "mahasiswa": [],
        "matkul": [],
        "absensi": [],
        "pengaturan": {"offset_detik": 0},
    }


def buat_data_awal(waktu=None):
    """Data awal aplikasi yang disimpan di memori.

    Berisi daftar mahasiswa contoh dan jadwal mingguan bawaan. Jika `waktu`
    diberikan, ditambahkan juga dua mata kuliah yang berlangsung pada hari
    tersebut agar fitur absensi langsung bisa dicoba.
    """
    data = buat_data_kosong()
    data["mahasiswa"] = [Mahasiswa(nim, nama).to_dict()
                         for nim, nama in DATA_MAHASISWA_CONTOH]
    data["matkul"] = [MataKuliah(*mk).to_dict() for mk in JADWAL_AWAL]
    if waktu is not None:
        isi_data_contoh(data, waktu)
    return data


# --------------------------------------------------------------------------
# Waktu
# --------------------------------------------------------------------------
def parse_jam(teks):
    return datetime.strptime(teks, "%H:%M").time()


def sekarang(data=None):
    """Waktu lokal WIB (naive). Mendukung offset simulasi untuk demo/uji."""
    nyata = datetime.now(ZONA).replace(tzinfo=None, microsecond=0)
    offset = 0
    if data:
        offset = data.get("pengaturan", {}).get("offset_detik", 0)
    return nyata + timedelta(seconds=offset)


def atur_waktu_simulasi(data, waktu=None):
    """waktu=None mengembalikan ke waktu nyata."""
    nyata = datetime.now(ZONA).replace(tzinfo=None, microsecond=0)
    data["pengaturan"]["offset_detik"] = (
        0 if waktu is None else int((waktu - nyata).total_seconds())
    )


# --------------------------------------------------------------------------
# Pencarian data
# --------------------------------------------------------------------------
def cari_mahasiswa(data, nim):
    for m in data["mahasiswa"]:
        if m["nim"] == nim:
            return m
    return None


def cari_matkul(data, kode):
    for m in data["matkul"]:
        if m["kode"] == kode:
            return m
    return None


def rekap_mahasiswa(data, nim):
    """Statistik kehadiran satu mahasiswa dari seluruh absensi tercatat."""
    catatan = [a for a in data["absensi"] if a["nim"] == nim]
    terlambat = [a for a in catatan if a["status"] == STATUS_TERLAMBAT]
    return {
        "Total Absen": len(catatan),
        STATUS_TEPAT: len(catatan) - len(terlambat),
        STATUS_TERLAMBAT: len(terlambat),
        "Total Menit Terlambat": sum(a["menit_terlambat"] for a in terlambat),
    }


# --------------------------------------------------------------------------
# Validasi
# --------------------------------------------------------------------------
def validasi_data(data, jenis, isian):
    """Mengembalikan daftar pesan error (kosong = valid)."""
    galat = []
    if jenis == "mahasiswa":
        nim = isian.get("nim", "").strip()
        nama = isian.get("nama", "").strip()
        if not (nim.isdigit() and 5 <= len(nim) <= 15):
            galat.append("NIM harus berupa angka (5-15 digit).")
        elif cari_mahasiswa(data, nim):
            galat.append("NIM sudah terdaftar.")
        if len(nama) < 2:
            galat.append("Nama minimal 2 karakter.")
    elif jenis == "matkul":
        kode = isian.get("kode", "").strip()
        if not kode or not kode.replace("-", "").replace("_", "").isalnum():
            galat.append("Kode hanya boleh huruf, angka, '-' atau '_'.")
        elif isian.get("_baru", True) and cari_matkul(data, kode):
            galat.append("Kode mata kuliah sudah ada.")
        if len(isian.get("nama", "").strip()) < 2:
            galat.append("Nama mata kuliah minimal 2 karakter.")
        if isian.get("hari") not in HARI:
            galat.append("Hari tidak valid.")
        try:
            parse_jam(isian.get("jam_mulai", ""))
        except ValueError:
            galat.append("Format jam harus HH:MM.")
        durasi = isian.get("durasi_menit", 0)
        if not 10 <= durasi <= 480:
            galat.append("Durasi kuliah harus 10-480 menit.")
        elif not 0 <= isian.get("toleransi_menit", -1) <= durasi:
            galat.append("Toleransi harus 0 sampai durasi kuliah.")
    return galat


# --------------------------------------------------------------------------
# Kelola data & jadwal
# --------------------------------------------------------------------------
def tambah_mahasiswa(data, nim, nama):
    galat = validasi_data(data, "mahasiswa", {"nim": nim, "nama": nama})
    if not galat:
        data["mahasiswa"].append(Mahasiswa(nim.strip(), nama.strip()).to_dict())
    return galat


def hapus_mahasiswa(data, nim):
    data["mahasiswa"] = [m for m in data["mahasiswa"] if m["nim"] != nim]
    data["absensi"] = [a for a in data["absensi"] if a["nim"] != nim]
    for mk in data["matkul"]:
        mk["peserta"] = [p for p in mk.get("peserta", []) if p != nim]


def kelola_jadwal(data, aksi, matkul=None, kode=None):
    """aksi: 'tambah' | 'ubah' | 'hapus'. Mengembalikan daftar error."""
    if aksi == "hapus":
        data["matkul"] = [m for m in data["matkul"] if m["kode"] != kode]
        data["absensi"] = [a for a in data["absensi"] if a["kode"] != kode]
        return []
    if aksi not in ("tambah", "ubah") or matkul is None:
        return ["Aksi tidak dikenal."]
    galat = validasi_data(data, "matkul", {**matkul, "_baru": aksi == "tambah"})
    if galat:
        return galat
    mk = MataKuliah.dari_dict({**matkul, "kode": matkul["kode"].strip(),
                               "nama": matkul["nama"].strip()}).to_dict()
    if aksi == "tambah":
        data["matkul"].append(mk)
    else:
        for i, lama in enumerate(data["matkul"]):
            if lama["kode"] == mk["kode"]:
                data["matkul"][i] = mk
                break
    return []


def jadwal_hari_ini(data, tgl):
    hari = HARI[tgl.weekday()]
    hasil = [m for m in data["matkul"] if m["hari"] == hari]
    return sorted(hasil, key=lambda m: m["jam_mulai"])


# --------------------------------------------------------------------------
# Absensi & keterlambatan
# --------------------------------------------------------------------------
def hitung_keterlambatan(jam_mulai, waktu_absen, toleransi_menit):
    """Mengembalikan (status, menit_terlambat).

    Selama selisih dari jam mulai <= toleransi, status Tepat Waktu (0 menit).
    Jika lewat toleransi, status Terlambat dan menit dihitung dari jam mulai.
    """
    mulai = datetime.combine(waktu_absen.date(), parse_jam(jam_mulai))
    detik = (waktu_absen - mulai).total_seconds()
    if detik <= toleransi_menit * 60:
        return STATUS_TEPAT, 0
    return STATUS_TERLAMBAT, int(detik // 60)


def sudah_absen(data, nim, kode, tgl):
    iso = tgl.isoformat()
    return any(a["nim"] == nim and a["kode"] == kode and a["tanggal"] == iso
               for a in data["absensi"])


def catat_absensi(data, nim, kode, waktu):
    """Mengembalikan (berhasil, pesan, catatan)."""
    if not cari_mahasiswa(data, nim):
        return False, "NIM tidak terdaftar.", None
    mk = cari_matkul(data, kode)
    if not mk:
        return False, "Mata kuliah tidak ditemukan.", None
    m = MataKuliah.dari_dict(mk)
    if m.peserta and nim not in m.peserta:
        return False, "Anda bukan peserta mata kuliah ini.", None
    tgl = waktu.date()
    if HARI[tgl.weekday()] != m.hari:
        return False, f"Mata kuliah ini dijadwalkan hari {m.hari}.", None
    buka = m.mulai(tgl) - timedelta(minutes=BUKA_SEBELUM_MENIT)
    if waktu < buka:
        return False, f"Absensi baru dibuka pukul {buka:%H:%M}.", None
    if waktu > m.selesai(tgl):
        return False, "Perkuliahan sudah selesai, absensi ditutup.", None
    if sudah_absen(data, nim, kode, tgl):
        return False, "Anda sudah absen untuk mata kuliah ini hari ini.", None
    status, menit = hitung_keterlambatan(m.jam_mulai, waktu, m.toleransi_menit)
    rec = Absensi(nim, kode, tgl.isoformat(), waktu.strftime("%H:%M:%S"),
                  status, menit).to_dict()
    data["absensi"].append(rec)
    if status == STATUS_TEPAT:
        return True, "Absensi berhasil. Anda tepat waktu.", rec
    return True, f"Absensi tercatat. Anda terlambat {menit} menit.", rec


# --------------------------------------------------------------------------
# Rekap & monitoring
# --------------------------------------------------------------------------
def buat_rekap(data, tgl, kode=None, waktu_sekarang=None):
    """Daftar baris rekap untuk satu tanggal (semua mata kuliah di hari itu
    atau satu mata kuliah). Yang belum absen setelah kuliah selesai dihitung
    Tidak Hadir; sebelum itu dicatat Belum Absen."""
    waktu_sekarang = waktu_sekarang or sekarang(data)
    iso = tgl.isoformat()
    semua_nim = [m["nim"] for m in data["mahasiswa"]]
    nama = {m["nim"]: m["nama"] for m in data["mahasiswa"]}
    baris = []
    for mk in data["matkul"]:
        if kode and mk["kode"] != kode:
            continue
        m = MataKuliah.dari_dict(mk)
        if m.hari != HARI[tgl.weekday()]:
            continue
        peserta = [n for n in (m.peserta or semua_nim) if n in nama]
        catatan = {a["nim"]: a for a in data["absensi"]
                   if a["kode"] == m.kode and a["tanggal"] == iso}
        sudah_selesai = (tgl < waktu_sekarang.date()
                         or waktu_sekarang >= m.selesai(tgl))
        for nim in peserta:
            a = catatan.get(nim)
            if a:
                status, jam, menit = a["status"], a["waktu"], a["menit_terlambat"]
            else:
                status = STATUS_TIDAK_HADIR if sudah_selesai else STATUS_BELUM
                jam, menit = "-", 0
            baris.append({
                "Tanggal": iso, "Kode": m.kode, "Mata Kuliah": m.nama,
                "NIM": nim, "Nama": nama[nim], "Jam Absen": jam,
                "Status": status, "Menit Terlambat": menit,
            })
    return baris


def ringkas_rekap(baris):
    hasil = {"Peserta": len(baris), STATUS_TEPAT: 0, STATUS_TERLAMBAT: 0,
             STATUS_TIDAK_HADIR: 0, STATUS_BELUM: 0}
    for b in baris:
        hasil[b["Status"]] += 1
    return hasil


def monitoring_mahasiswa(data):
    """Ringkasan keterlambatan per mahasiswa dari seluruh absensi tercatat."""
    baris = []
    for m in data["mahasiswa"]:
        catatan = [a for a in data["absensi"] if a["nim"] == m["nim"]]
        terlambat = [a for a in catatan if a["status"] == STATUS_TERLAMBAT]
        total = sum(a["menit_terlambat"] for a in terlambat)
        baris.append({
            "NIM": m["nim"], "Nama": m["nama"], "Total Absen": len(catatan),
            "Tepat Waktu": len(catatan) - len(terlambat),
            "Terlambat": len(terlambat), "Total Menit Terlambat": total,
            "Rata-rata Menit": round(total / len(terlambat), 1) if terlambat else 0,
        })
    return sorted(baris, key=lambda b: (-b["Total Menit Terlambat"], b["NIM"]))


# --------------------------------------------------------------------------
# Data awal & data contoh (untuk demo)
# --------------------------------------------------------------------------
# (kode, nama, hari, jam_mulai, durasi_menit, toleransi_menit, peserta)
JADWAL_AWAL = [
    ("OAK", "Organisasi dan Arsitektur Komputer", "Senin", "08:00", 60, 5, []),
]

DATA_MAHASISWA_CONTOH = [
    ("0110226003", "ALRASYA DEVENDRA"),
    ("0110226004", "HANIF AL GHIFARI"),
    ("0110226005", "SUCI FRANANDWITA"),
    ("0110226008", "RUSQI YUDHA WASTU"),
    ("0110226009", "AMAM MARWA"),
    ("0110226013", "SEBASTIAN ABDILAH"),
    ("0110226015", "MUHAMMAD NAFIS NASHRULLAH"),
    ("0110226017", "M. RAJA MANGI MARISA"),
    ("0110226019", "FAISAL FEBRIANSYAH"),
    ("0110226020", "NAUFAL HENRY PUTRA"),
    ("0110226021", "AUFA DZAKY ZUHDI WICAKSONO"),
    ("0110226024", "MUHAMMAD RIFHAN KASYFA"),
    ("0110226025", "APRINALDI"),
    ("0110226031", "TINUK NIKE WIDI ASMORO"),
    ("0110226035", "MOHAMMAD ZIDANE ALKAAF"),
    ("0110226036", "MOHAMMAD HARITS NAWFAL RAMADHANA"),
    ("0110226038", "ABDULLAH AZZAM"),
    ("0110226042", "DION NUGRAHA MUHARAMSYAH"),
    ("0110226045", "NUR FAIJATUL ANISA"),
    ("0110226047", "MUHAMMAD ALGHIFARI MALIK"),
    ("0110226050", "RAHMAT CAMPA AULIA"),
    ("0110226053", "ADLI FADLURAHMAN"),
    ("0110226054", "SITI RAHMA PEBRIANTI"),
    ("0110226056", "WAFA AULIYA LUBIS"),
    ("0110226057", "ZULFAA JAUZAA"),
    ("0110226059", "RAGA SAMBANG KUMARA"),
    ("0110226061", "RAFI ATHAILLAH RAHMAN"),
    ("0110226062", "RAFI AHMAD FAUZI"),
    ("0110226064", "MUHAMMAD ALVARREL ATTA ALWI"),
    ("0110226069", "INTAN NIRMALA"),
    ("0110226071", "MUHAMMAD RASYID RIDHO"),
    ("0110226075", "NURUL AMALIA"),
    ("0110226076", "RIZKIA AULADINA"),
    ("0110226078", "LAISHAH NOVA TRIANI AZZAHRA"),
    ("0110226079", "MUHAMMAD DINNU"),
    ("0110226081", "AFDIAH HASANAH LUBIS"),
    ("0110226082", "MUHAMMAD BAITURRAHIM"),
    ("0110226083", "ISRA AGUSTINA"),
    ("0110226086", "ARGA UZUMAKI DWIYAN"),
    ("0110226088", "SYAMINDERA WAHYU DHARMAWAN"),
    ("0110226089", "RAFA APRLYANI A'ZAHRA"),
    ("0110226090", "MILLAH HANIFAH"),
    ("0110226091", "SEFTIAN AJIE SAPUTRA"),
    ("0110226094", "MUHAMAD RASYA FATTAH AR RIZQY"),
    ("0110226096", "DELI PERMATA SARI"),
    ("0110226097", "RASYA NUR RAMADHAN"),
    ("0110226098", "RADEN AHMAD HABIBILLAH"),
    ("0110226099", "MUHAMMAD RIFQI ABDULLAH"),
    ("0110226100", "ZIDANE HAFIZH ALI"),
    ("0110226102", "MUHAMMAD RASYAD ZAIN"),
    ("0110226108", "ZASKIA RASYA AMALIAH"),
    ("0110226112", "MUHAMMAD AZRIEL ILHAM"),
    ("0110226113", "FAHRI APRIZAL"),
    ("0110226114", "DHEZAN SHAKTI AL HAJJ"),
    ("0110226118", "CHRISTIAN SOYA NIRON"),
    ("0110226120", "RAZZAN RIZQI SUWONDO"),
    ("0110226121", "HABIBI MUDZAKIR"),
    ("0110226122", "HANIF PUTRA BHAKTI"),
    ("0110226123", "ABDULLAH QOWIY"),
    ("0110226124", "FAHRI AKBAR FADILAH"),
    ("0110226125", "FIKRI AQSA ROBAIN"),
    ("0110226131", "HERNI"),
    ("0110226132", "ASYIFA FAUZIAH"),
    ("0110226134", "FITRI RAHMA"),
    ("0110226136", "GAYS GAZALBA"),
    ("0110226139", "ARKAN ZAHRAN RAMADHAN"),
    ("0110226140", "MUHAMMAD YASIR FAUZAN"),
    ("0110226143", "JUNIATUN TANJUNG"),
    ("0110226146", "RHIKY SETIAWAN"),
    ("0110226150", "MUHAMMAD ALIEFI ZIKRI"),
    ("0110226153", "AISYAH NABILA RAHMAH"),
    ("0110226154", "SOFIYYAH"),
    ("0110226158", "MUHAMMAD AYYAS ATTAUHIDA"),
    ("0110226159", "KAISSA NARARYA RAFIF"),
    ("0110226160", "SYAHLINA RAIDIN SITUMEANG"),
    ("0110226163", "MUHAMMAD NOVAL REZA RAMADHAN"),
    ("0110226164", "ALNOV BAYHAQI"),
    ("0110226167", "NASYWAH RASYADAH"),
    ("0110226170", "MUH ALFINA REZA"),
    ("0110226173", "RADITHYA ARDHANI"),
    ("0110226175", "MUHAMMAD ABDUL MALIK"),
    ("0110226177", "LHUTFI ARIF FRIDUAR"),
    ("0110226182", "SUHAIL ASLAM"),
    ("0110226186", "FATIH ABDULLAH AZZAM"),
]


def isi_data_contoh(data, waktu):
    for nim, nama in DATA_MAHASISWA_CONTOH:
        if not cari_mahasiswa(data, nim):
            data["mahasiswa"].append(Mahasiswa(nim, nama).to_dict())
    hari = HARI[waktu.weekday()]
    awal = waktu - timedelta(minutes=20)
    if awal.date() != waktu.date():
        awal = datetime.combine(waktu.date(), time(0, 0))
    nanti = waktu + timedelta(minutes=60)
    if nanti.date() != waktu.date():
        nanti = datetime.combine(waktu.date(), time(23, 0))
    for kode, nama_mk, mulai, tol in [("DDP", "Dasar-Dasar Pemrograman", awal, 10),
                                      ("ALGO", "Algoritma dan Struktur Data", nanti, 5)]:
        if not cari_matkul(data, kode):
            data["matkul"].append(MataKuliah(
                kode, nama_mk, hari, mulai.strftime("%H:%M"), 120, tol, []
            ).to_dict())
