"""Komponen tampilan SmartAttend (CSS dan elemen HTML kecil)."""
import html

import streamlit as st

WARNA = {
    "indigo": "#4F46E5",
    "hijau": "#10B981",
    "kuning": "#F59E0B",
    "merah": "#EF4444",
    "abu": "#64748B",
}

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700&display=swap');

html, body, [class*="css"], .stApp, button, input, textarea, select {
    font-family: 'Poppins', 'Segoe UI', sans-serif !important;
}
#MainMenu, footer { visibility: hidden; }
[data-testid="stHeader"] { background: transparent; }
.block-container { padding-top: 2rem; padding-bottom: 3rem; max-width: 1200px; }

/* Sidebar */
[data-testid="stSidebar"] {
    background: #FFFFFF;
    border-right: 1px solid #E5E7EB;
}
.sa-brand { display:flex; align-items:center; gap:10px; margin-bottom:6px; }
.sa-brand .logo {
    width:40px; height:40px; border-radius:12px; display:flex;
    align-items:center; justify-content:center; font-size:20px; color:#fff;
    background: linear-gradient(135deg, #4F46E5, #7C3AED);
}
.sa-brand .nama { font-weight:700; font-size:1.2rem; color:#1E1B4B; }
.sa-user {
    background:#EEF2FF; border-radius:14px; padding:12px 14px; margin:10px 0 14px;
}
.sa-user .n { font-weight:600; color:#1E1B4B; }
.sa-user .p { font-size:.8rem; color:#4F46E5; font-weight:500; }

/* Hero */
.sa-hero {
    background: linear-gradient(135deg, #4F46E5 0%, #7C3AED 100%);
    color:#fff; border-radius:20px; padding:26px 30px; margin-bottom:22px;
    box-shadow: 0 10px 30px rgba(79,70,229,.25);
}
.sa-hero h1 { color:#fff; font-size:1.7rem; margin:0 0 4px; padding:0; font-weight:700; }
.sa-hero p { color:rgba(255,255,255,.85); margin:0; font-size:.95rem; }

/* Kartu metrik */
.sa-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(150px,1fr));
           gap:14px; margin:6px 0 20px; }
.sa-card {
    background:#fff; border-radius:16px; padding:16px 18px;
    border:1px solid #E5E7EB; border-left:6px solid var(--c);
    box-shadow:0 2px 8px rgba(15,23,42,.05);
}
.sa-card .l { font-size:.78rem; color:#64748B; font-weight:500; }
.sa-card .v { font-size:1.9rem; font-weight:700; color:#0F172A; line-height:1.2; }

/* Ikon Material Symbols (menggunakan font bawaan Streamlit) */
.sa-ikon {
    font-family: 'Material Symbols Rounded' !important;
    font-weight: normal;
    font-style: normal;
    font-size: 1em;
    line-height: 1;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    vertical-align: middle;
    -webkit-font-smoothing: antialiased;
    font-variation-settings: 'FILL' 0, 'wght' 500, 'GRAD' 0, 'opsz' 24;
    user-select: none;
}
.sa-ikon-hero { font-size: 1.05em; vertical-align: -0.16em; margin-left: 6px; }

/* Info chips */
.sa-info {
    background:#fff; border:1px solid #E5E7EB; border-radius:16px;
    padding:16px 20px; margin:8px 0 14px; box-shadow:0 2px 8px rgba(15,23,42,.05);
}
.sa-info .t { font-weight:600; font-size:1.05rem; color:#1E1B4B; margin-bottom:8px; }
.sa-chip {
    display:inline-flex; align-items:center; gap:5px; padding:4px 12px; margin:0 8px 6px 0; border-radius:999px;
    background:#EEF2FF; color:#4338CA; font-size:.8rem; font-weight:500;
}
.sa-chip .sa-ikon { font-size: 1.15em; }
.sa-chip.ok { background:#D1FAE5; color:#047857; }
.sa-chip.warn { background:#FEF3C7; color:#B45309; }
.sa-chip.off { background:#FEE2E2; color:#B91C1C; }

/* Judul bagian */
h2, h3, h4 { color:#1E1B4B; font-weight:600; }

/* Tombol */
.stButton > button, .stFormSubmitButton > button, .stDownloadButton > button {
    border-radius:12px; font-weight:600; padding:.55rem 1.2rem; transition: all .15s;
}
.stButton > button[kind="primary"], .stFormSubmitButton > button[kind="primary"] {
    background: linear-gradient(135deg, #4F46E5, #7C3AED); border:none; color:#fff;
}
.stButton > button:hover, .stFormSubmitButton > button:hover {
    transform: translateY(-1px); box-shadow:0 6px 16px rgba(79,70,229,.25);
}

/* Form dan input */
[data-testid="stForm"] {
    background:#fff; border-radius:18px; border:1px solid #E5E7EB;
    padding:22px; box-shadow:0 4px 14px rgba(15,23,42,.06);
}
[data-testid="stDataFrame"] { border-radius:14px; overflow:hidden;
    border:1px solid #E5E7EB; }
button[data-baseweb="tab"] { font-weight:600; }

/* Halaman pemilihan peran */
.sa-login-logo {
    width:72px; height:72px; margin:0 auto 12px; border-radius:22px; display:flex;
    align-items:center; justify-content:center; font-size:36px; color:#fff;
    background: linear-gradient(135deg, #4F46E5, #7C3AED);
    box-shadow:0 10px 24px rgba(79,70,229,.35);
}
.sa-login-judul { text-align:center; font-size:2rem; font-weight:700; color:#1E1B4B; }
.sa-login-sub { text-align:center; color:#64748B; margin-bottom:18px; font-size:.95rem; }
.sa-role {
    background:#fff; border:1px solid #E5E7EB; border-radius:18px; padding:22px 18px;
    text-align:center; margin-bottom:12px; min-height:200px;
    box-shadow:0 4px 14px rgba(15,23,42,.06);
}
.sa-role .ikon {
    width:56px; height:56px; margin:0 auto 12px; border-radius:16px; display:flex;
    align-items:center; justify-content:center; font-size:28px; color:#fff;
    background: linear-gradient(135deg, #4F46E5, #7C3AED);
    box-shadow:0 8px 18px rgba(79,70,229,.30);
}
.sa-role .t { font-weight:600; font-size:1.15rem; color:#1E1B4B; margin-bottom:6px; }
.sa-role .d { color:#64748B; font-size:.85rem; line-height:1.45; }
"""


def pasang_tema():
    st.markdown(f"<style>{CSS}</style>", unsafe_allow_html=True)


def _ikon_html(nama, kelas=""):
    cls = f"sa-ikon {kelas}".strip()
    return f'<span class="{cls}" aria-hidden="true">{html.escape(nama)}</span>'


def hero(judul, subjudul="", ikon=None):
    ikon_html = _ikon_html(ikon, "sa-ikon-hero") if ikon else ""
    st.markdown(
        f'<div class="sa-hero"><h1>{html.escape(judul)}{ikon_html}</h1>'
        f"<p>{html.escape(subjudul)}</p></div>",
        unsafe_allow_html=True,
    )


def kartu_metrik(item):
    """item: daftar (label, nilai, warna) dengan warna kunci dari WARNA."""
    isi = "".join(
        f'<div class="sa-card" style="--c:{WARNA.get(w, w)}">'
        f'<div class="l">{html.escape(str(l))}</div>'
        f'<div class="v">{html.escape(str(v))}</div></div>'
        for l, v, w in item
    )
    st.markdown(f'<div class="sa-grid">{isi}</div>', unsafe_allow_html=True)


def _render_chip(chip):
    teks, jenis = chip[0], chip[1]
    ikon = chip[2] if len(chip) > 2 else None
    isi_ikon = f"{_ikon_html(ikon)} " if ikon else ""
    return f'<span class="sa-chip {html.escape(jenis)}">{isi_ikon}<span>{html.escape(teks)}</span></span>'


def kartu_info(judul, chips):
    """chips: daftar (teks, jenis[, ikon]) dengan jenis '', 'ok', 'warn', 'off'."""
    c = "".join(_render_chip(chip) for chip in chips)
    st.markdown(
        f'<div class="sa-info"><div class="t">{html.escape(judul)}</div>{c}</div>',
        unsafe_allow_html=True,
    )


def brand_sidebar(nama, peran):
    st.markdown(
        f'<div class="sa-brand"><div class="logo">{_ikon_html("schedule")}</div>'
        '<div class="nama">SmartAttend</div></div>'
        f'<div class="sa-user"><div class="n">{html.escape(nama)}</div>'
        f'<div class="p">{html.escape(peran)}</div></div>',
        unsafe_allow_html=True,
    )


def header_beranda():
    st.markdown(
        f'<div class="sa-login-logo">{_ikon_html("schedule")}</div>'
        '<div class="sa-login-judul">SmartAttend</div>'
        '<div class="sa-login-sub">Absensi dan Monitoring Keterlambatan Mahasiswa</div>',
        unsafe_allow_html=True,
    )


def kartu_peran(judul, deskripsi, ikon):
    """Kartu pilihan peran pada halaman awal."""
    st.markdown(
        f'<div class="sa-role"><div class="ikon">{_ikon_html(ikon)}</div>'
        f'<div class="t">{html.escape(judul)}</div>'
        f'<div class="d">{html.escape(deskripsi)}</div></div>',
        unsafe_allow_html=True,
    )


_WARNA_STATUS = {
    "Tepat Waktu": "background-color:#D1FAE5;color:#047857;font-weight:600",
    "Terlambat": "background-color:#FEF3C7;color:#B45309;font-weight:600",
    "Tidak Hadir": "background-color:#FEE2E2;color:#B91C1C;font-weight:600",
    "Belum Absen": "background-color:#E5E7EB;color:#475569;font-weight:600",
}


def _gaya_status(nilai):
    return _WARNA_STATUS.get(nilai, "")


def tabel_status(df, kolom="Status"):
    """Kembalikan Styler dengan kolom status berwarna (fallback ke df biasa)."""
    try:
        st_ = df.style
        pemeta = st_.map if hasattr(st_, "map") else st_.applymap
        return pemeta(_gaya_status, subset=[kolom])
    except Exception:
        return df
