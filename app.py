import html
import os
import re
import sqlite3
import sys
import textwrap
import unicodedata

import requests
import streamlit as st

# ============================================================
# 1. KONFIGURASI PROJECT
# ============================================================

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(ROOT_DIR, "database", "rasanusa.db")

if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from src.agent.chatbot import kirim_pesan_chatbot
from src.services import culinary_explorer as culinary
from src.tools import ingredient_matcher as matcher
from src.tools import ingredient_substitution as substitution
from src.tools import portion_calculator as portion
from src.tools import recipe_variation as variation

matcher.db_path = DB_PATH
portion.db_path = DB_PATH
variation.db_path = DB_PATH
culinary.db_path = DB_PATH

st.set_page_config(
    page_title="RasaNusa AI",
    page_icon="🍲",
    layout="wide",
)

if not os.path.exists(DB_PATH):
    st.error("Database RasaNusa AI tidak ditemukan.")
    st.stop()


# ============================================================
# 2. DESAIN TAMPILAN (NAVY & WARM IVORY)
# ============================================================

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@600;700&display=swap');

    :root {
        --cream: #f7f8fa;
        --cream-light: #ffffff;
        --cream-dark: #e8edf4;
        --navy-dark: #162438;
        --navy: #1f334f;
        --navy-mid: #35547a;
        --gold-accent: #d4a373;
        --line: #d6e0ec;
    }

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }

    .stApp {
        background: linear-gradient(
            135deg,
            #f7f9fc 0%,
            #eef2f7 55%,
            #e3eaf3 100%
        );
        color: var(--navy-dark);
    }

    .main .block-container {
        max-width: 1350px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    h1, h2, h3 {
        color: var(--navy-dark);
    }

    p {
        line-height: 1.7;
    }

    /* SIDEBAR */
    [data-testid="stSidebar"] {
        background: linear-gradient(
            180deg,
            #111c2d 0%,
            #1d304b 55%,
            #2c476b 100%
        );
    }

    [data-testid="stSidebar"] * {
        color: #f4f7fb;
    }

    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        color: #d6e2f0;
    }

    [data-testid="stSidebar"] hr {
        border-color: rgba(255,255,255,0.18);
    }

    [data-testid="stSidebar"] .stRadio > label {
        color: #e6c69c;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 2px;
    }

    [data-testid="stSidebar"] .stRadio div[role="radiogroup"] {
        gap: 7px;
    }

    [data-testid="stSidebar"] .stRadio div[role="radiogroup"] label {
        padding: 10px 12px;
        border-radius: 9px;
        transition: background 0.2s ease, transform 0.2s ease;
    }

    [data-testid="stSidebar"] .stRadio div[role="radiogroup"] label:hover {
        background: rgba(255,255,255,0.12);
        transform: translateX(4px);
    }

    /* HEADER */
    .hero {
        background: linear-gradient(
            115deg,
            #142133 0%,
            #243d5e 58%,
            #466a96 100%
        );
        padding: 35px 38px;
        border-radius: 20px;
        color: #ffffff;
        margin-bottom: 25px;
        box-shadow: 0 10px 28px rgba(20,33,51,0.14);
    }

    .hero h1 {
        color: #ffffff;
        font-family: 'Playfair Display', serif;
        font-size: 39px;
        margin-bottom: 12px;
    }

    .hero p {
        color: #e3ebf5;
        font-size: 14px;
    }

    .hero-kicker {
        color: #e9c99e;
        font-size: 10px;
        font-weight: 700;
        letter-spacing: 3px;
        margin-bottom: 10px;
    }

    /* CHAT */
    .chat-intro {
        background: linear-gradient(
            120deg,
            #e7eef7,
            #ffffff
        );
        border: 1px solid #d5e0ed;
        padding: 23px 25px;
        border-radius: 16px;
        margin: 15px 0 22px 0;
        color: #24364d;
        line-height: 1.8;
    }

    [data-testid="stChatMessage"] {
        background: rgba(255,255,255,0.92);
        border: 1px solid #dce5f0;
        border-radius: 15px;
        padding: 14px;
        margin-bottom: 12px;
    }

    [data-testid="stChatInput"] {
        border: 1px solid #c9d6e6;
        border-radius: 14px;
        background: #ffffff;
    }

    /* BUTTON */
    div[data-testid="stButton"] button {
        border-radius: 10px;
        font-weight: 600;
        border: 1px solid #35547a;
        color: #1f334f;
        background: #ffffff;
        transition: transform 0.18s ease, box-shadow 0.18s ease, background 0.2s ease !important;
    }

    div[data-testid="stButton"] button[kind="primary"] {
        background: linear-gradient(120deg, #17263b, #35547a);
        color: #ffffff;
        border: none;
    }

    div[data-testid="stButton"] button:hover {
        border-color: #162438;
        color: #111c2d;
        transform: translateY(-2px);
        box-shadow: 0 6px 14px rgba(22,36,56,0.16);
    }

    div[data-testid="stButton"] button:active {
        transform: translateY(0);
    }

    /* INPUT */
    div[data-testid="stTextInput"] input,
    div[data-testid="stTextArea"] textarea,
    div[data-testid="stSelectbox"] div[data-baseweb="select"] > div {
        border-radius: 10px;
        border-color: #c9d6e6;
        background: #ffffff;
    }

    /* EXPANDER */
    div[data-testid="stExpander"] {
        border: 1px solid #d7e1ed;
        border-radius: 12px;
        background: rgba(255,255,255,0.94);
        transition: transform 0.2s ease, box-shadow 0.2s ease, border-color 0.2s ease;
    }

    div[data-testid="stExpander"]:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 16px rgba(22,36,56,0.08);
        border-color: #7c9bc2;
    }

    /* CARD */
    .info-card {
        background: linear-gradient(
            145deg,
            #ffffff,
            #edf2f8
        );
        border: 1px solid #d6e0ec;
        padding: 20px;
        border-radius: 14px;
        min-height: 125px;
        box-shadow: 0 5px 16px rgba(22,36,56,0.06);
        transition: transform 0.25s ease, box-shadow 0.25s ease;
    }

    .info-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 12px 24px rgba(22,36,56,0.12);
    }

    .info-card h3 {
        color: #1f334f;
        font-size: 18px;
    }

    /* TRANSISI HALUS */
    @keyframes fadeSlideUp {
        from {
            opacity: 0;
            transform: translateY(14px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }

    .hero,
    .chat-intro,
    .info-card,
    [data-testid="stChatMessage"],
    [data-testid="stExpander"] {
        animation: fadeSlideUp 0.5s ease-out both;
    }

    /* FOOTER */
    .footer {
        text-align: center;
        padding: 25px 10px;
        color: #5b6e87;
        border-top: 1px solid #d6e0ec;
        margin-top: 35px;
    }

    .footer h3 {
        font-family: 'Playfair Display', serif;
        color: #1f334f;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# ============================================================
# 3. MEMBERSIHKAN JUDUL DAN DUPLIKAT
# ============================================================

SINGKATAN_BAKU = {
    "yg": "yang",
    "dgn": "dengan",
    "utk": "untuk",
    "bhn": "bahan",
    "bumbu": "bumbu",
    "dkk": "",
    "dll": "",
    "sdm": "sendok makan",
    "sdt": "sendok teh",
    "gr": "gram",
    "ml": "mililiter",
    "bh": "buah",
    "btg": "batang",
    "lbr": "lembar",
    "siung": "siung",
}

SINGKATAN_DIIZINKAN = {"ai", "mpasi", "bbq", "msg"}


def normalisasi_singkatan(teks):
    def _ganti(match):
        kata = match.group(0)
        kunci = kata.lower().rstrip(".")
        if kunci in SINGKATAN_DIIZINKAN:
            return kata
        if kunci in SINGKATAN_BAKU:
            pengganti = SINGKATAN_BAKU[kunci]
            if not pengganti:
                return ""
            return pengganti.upper() if kata.isupper() else pengganti
        # Opsional: hapus singkatan 1 huruf sisa (kecuali "a")
        if len(kunci) == 1 and kunci != "a":
            return ""
        return kata

    teks = re.sub(r"\b[A-Za-z]{1,6}\.?\b", _ganti, str(teks or ""))
    return re.sub(r"\s+", " ", teks).strip(" ,.-:;")

KATA_SAMPAH_JUDUL = {
    "moms", "mom", "bunda", "bund", "mama", "mah",
    "ala rumahan", "simple", "praktis", "enak banget",
    "anti gagal", "wajib coba", "resep",
}

SINGKATAN_BAKU = {
    "yg": "yang",
    "dgn": "dengan",
    "utk": "untuk",
    "bhn": "bahan",
    "bumbu": "bumbu",
    "dkk": "",
    "dll": "",
    "sdm": "sendok makan",
    "sdt": "sendok teh",
    "gr": "gram",
    "ml": "mililiter",
    "bh": "buah",
    "btg": "batang",
    "lbr": "lembar",
    "siung": "siung",
}

SINGKATAN_DIIZINKAN = {"ai", "mpasi", "bbq", "msg"}
def bersihkan_teks_tampilan(teks):
    teks = html.unescape(str(teks or ""))
    teks = re.sub(r"<[^>]+>", " ", teks)

    # Hapus emoji & simbol dekoratif (termasuk variation selector)
    teks = "".join(
        ch for ch in teks
        if unicodedata.category(ch) not in ("So", "Sk", "Cf")
        and ch != "\ufe0f"
    )

    # Rapikan titik-titik berlebih / elipsis di akhir atau tengah
    teks = re.sub(r"\.{2,}|…+", " ", teks)

    # Hapus kata sapaan/promo umum di judul (case-insensitive)
    for kata in KATA_SAMPAH_JUDUL:
        teks = re.sub(rf"\b{re.escape(kata)}\b", " ", teks, flags=re.IGNORECASE)

    # Bersihkan tanda baca yatim setelah pemotongan
    teks = re.sub(r"\s*[-–—|/•·]+\s*", " ", teks)
    teks = re.sub(r"\s+", " ", teks).strip(" ,.-:;")
    return teks

def ambil_kolom_resep(resep, index, default=""):
    if isinstance(resep, (list, tuple)) and len(resep) > index:
        val = resep[index]
        return default if val is None else val
    return default


def bersihkan_judul(judul):
    judul = str(judul or "").strip()
    judul = re.sub(r"^\s*\d+\s*[.)\-:]\s*|^\s*\d+\s+", "", judul)
    judul = re.sub(r"\s*#[\w-]+", "", judul)
    judul = re.sub(r"\s*\([^()]*\)\s*$", "", judul)
    judul = re.sub(r"\s*\[[^\]]*\]\s*$", "", judul)
    judul = "".join(
        karakter
        for karakter in judul
        if unicodedata.category(karakter) not in ("So", "Sk", "Cf")
        and karakter != "\ufe0f"
    )
    judul = re.sub(r"[.\s…]+$", "", judul)
    return re.sub(r"\s+", " ", judul).strip()


def kunci_judul(judul):
    judul = bersihkan_judul(judul).lower()
    judul = unicodedata.normalize("NFKD", judul)
    judul = "".join(
        karakter for karakter in judul if not unicodedata.combining(karakter)
    )
    judul = re.sub(r"[^a-z0-9 ]", " ", judul)
    return re.sub(r"\s+", " ", judul).strip()


def hapus_duplikat_resep(daftar_resep):
    hasil = []
    judul_terpakai = set()

    for resep in daftar_resep or []:
        kunci = kunci_judul(ambil_kolom_resep(resep, 1, ""))
        if not kunci or kunci in judul_terpakai:
            continue
        judul_terpakai.add(kunci)
        hasil.append(resep)

    return hasil


def resep_boleh_tampil(resep):
    judul = str(ambil_kolom_resep(resep, 1, "")).lower()
    return "lunchboxset" not in judul


def rapikan_daftar_resep(daftar_resep):
    tersaring = [
        resep for resep in (daftar_resep or []) if resep_boleh_tampil(resep)
    ]
    return hapus_duplikat_resep(tersaring)


# ============================================================
# 4. PENCARIAN FOTO WIKIMEDIA COMMONS
# ============================================================

KATA_DILARANG = [
    "cart", "gerobak", "vendor", "seller", "food stall",
    "street stall", "market stall", "food truck", "kiosk",
    "booth", "poster", "logo", "illustration", "drawing",
    "painting", "menu board",
]


def bersihkan_html(teks):
    teks = html.unescape(str(teks or ""))
    teks = re.sub(r"<[^>]+>", " ", teks)
    return re.sub(r"\s+", " ", teks).strip()


def token_makanan(nama):
    kata = re.findall(r"[a-z0-9]+", str(nama).lower())
    kata_umum = {
        "makanan", "masakan", "indonesia", "indonesian",
        "traditional", "food", "dish", "photo", "photography",
        "khas", "daerah",
    }
    return [item for item in kata if item not in kata_umum]


def skor_foto(nama_makanan, judul, tag_text, width, height):
    teks_judul = str(judul).lower()
    teks_lengkap = f"{teks_judul} {str(tag_text).lower()}"

    if any(kata in teks_judul for kata in KATA_DILARANG):
        return -1

    if min(width, height) < 250:
        return -1

    token = token_makanan(nama_makanan)
    if not token:
        return -1

    cocok_judul = sum(1 for kata in token if kata in teks_judul)
    cocok_total = sum(1 for kata in token if kata in teks_lengkap)
    if cocok_total < 1:
        return -1

    skor = cocok_judul * 15 + cocok_total * 5
    skor += min(width, height) / 1000
    if min(width, height) >= 800:
        skor += 5
    if min(width, height) >= 1200:
        skor += 10
    return skor


def ambil_meta_val(metadata, key, default=""):
    if not isinstance(metadata, dict):
        return default
    entry = metadata.get(key)
    if isinstance(entry, dict):
        return entry.get("value", default)
    return default


@st.cache_data(ttl=604800, show_spinner=False)
def cari_foto_wikimedia(nama_makanan, konteks="Indonesia"):
    query = f'"{nama_makanan}" {konteks} food'.strip()

    params = {
        "action": "query",
        "generator": "search",
        "gsrsearch": query,
        "gsrnamespace": 6,
        "gsrlimit": 30,
        "prop": "imageinfo",
        "iiprop": "url|size|extmetadata",
        "iiurlwidth": 1200,
        "format": "json",
    }
    headers = {
        "User-Agent": "RasaNusaAI/1.0 (educational recipe project)"
    }

    try:
        response = requests.get(
            "https://commons.wikimedia.org/w/api.php",
            params=params,
            headers=headers,
            timeout=(5, 20),
        )
        response.raise_for_status()
        data = response.json()

        pages = data.get("query", {}).get("pages", {})
        kandidat = []

        for page in pages.values():
            title = page.get("title", "")
            image_info = page.get("imageinfo", [])
            if not image_info:
                continue

            info = image_info[0]
            mime = info.get("mime", "")
            if not mime.startswith("image/") or mime == "image/svg+xml":
                continue

            width = int(info.get("width") or 0)
            height = int(info.get("height") or 0)
            metadata = info.get("extmetadata", {})

            description = bersihkan_html(
                ambil_meta_val(metadata, "ImageDescription", "")
            )
            skor = skor_foto(nama_makanan, title, description, width, height)
            if skor < 0:
                continue

            image_url = info.get("thumburl") or info.get("url")
            if not image_url:
                continue

            creator = bersihkan_html(ambil_meta_val(metadata, "Artist", ""))
            license_name = bersihkan_html(
                ambil_meta_val(metadata, "LicenseShortName", "Tidak diketahui")
            )
            license_url = ambil_meta_val(metadata, "LicenseUrl", "")
            source_url = (
                ambil_meta_val(metadata, "descriptionshorturl", "")
                or info.get("descriptionurl")
                or "https://commons.wikimedia.org/"
            )

            kandidat.append(
                {
                    "url": image_url,
                    "judul": title.replace("File:", ""),
                    "fotografer": creator or "Tidak diketahui",
                    "lisensi": license_name,
                    "lisensi_url": license_url,
                    "sumber": source_url,
                    "skor": skor,
                    "lebar": width,
                    "tinggi": height,
                    "provider": "Wikimedia Commons",
                }
            )

        if kandidat:
            kandidat.sort(key=lambda x: x["skor"], reverse=True)
            return kandidat[0]
        return None

    except (requests.RequestException, ValueError, TypeError) as error:
        print("ERROR WIKIMEDIA:", error)
        return None

FOTO_KATEGORI = {
    "ayam": "https://images.unsplash.com/photo-1598103442097-8b74394b95c6?auto=format&fit=crop&w=1000&q=80",
    "daging": "https://images.unsplash.com/photo-1544025162-d76694265947?auto=format&fit=crop&w=1000&q=80",
    "sapi": "https://images.unsplash.com/photo-1544025162-d76694265947?auto=format&fit=crop&w=1000&q=80",
    "ikan": "https://images.unsplash.com/photo-1519708227418-c8fd9a32b7a2?auto=format&fit=crop&w=1000&q=80",
    "seafood": "https://images.unsplash.com/photo-1559339352-11d035aa65de?auto=format&fit=crop&w=1000&q=80",
    "soto": "https://images.unsplash.com/photo-1547592180-85f173990554?auto=format&fit=crop&w=1000&q=80",
    "sup": "https://images.unsplash.com/photo-1547592180-85f173990554?auto=format&fit=crop&w=1000&q=80",
    "nasi": "https://images.unsplash.com/photo-1512058564366-18510be2db19?auto=format&fit=crop&w=1000&q=80",
    "mie": "https://images.unsplash.com/photo-1569718212165-3a8278d5f624?auto=format&fit=crop&w=1000&q=80",
    "sayur": "https://images.unsplash.com/photo-1540420773420-3366772f4999?auto=format&fit=crop&w=1000&q=80",
    "tahu": "https://images.unsplash.com/photo-1546069901-ba9599a7e63c?auto=format&fit=crop&w=1000&q=80",
    "tempe": "https://images.unsplash.com/photo-1546069901-ba9599a7e63c?auto=format&fit=crop&w=1000&q=80",
    "kue": "https://images.unsplash.com/photo-1578985545062-69928b1d9587?auto=format&fit=crop&w=1000&q=80",
    "dessert": "https://images.unsplash.com/photo-1551024601-bec78aea704b?auto=format&fit=crop&w=1000&q=80",
    "minuman": "https://images.unsplash.com/photo-1544145945-f90425340c7e?auto=format&fit=crop&w=1000&q=80",
}

FALLBACK_URL = (
    "https://images.unsplash.com/photo-1504674900247-0877df9cc836"
    "?auto=format&fit=crop&w=1000&q=80"
)


def foto_fallback_kategori(nama_makanan, kategori=""):
    teks = f"{nama_makanan} {kategori}".lower()
    for kata_kunci, url in FOTO_KATEGORI.items():
        if kata_kunci in teks:
            return url
    return FALLBACK_URL


import urllib.parse

# Opsional: isi kalau ada nama resep spesifik yang mau dikunci fotonya
# Contoh: "mie aceh": "https://upload.wikimedia.org/..." atau "assets/mie_aceh.jpg"
FOTO_RESEP_MANUAL = {}


def _normalisasi_nama_resep(nama):
    teks = str(nama or "").lower()
    teks = re.sub(r"\([^)]*\)", " ", teks)
    teks = re.sub(r"[^a-z0-9\s]", " ", teks)
    kata_buang = {
        "ala", "rumahan", "simple", "praktis", "enak", "banget",
        "resep", "moms", "bunda", "khas", "daerah", "indonesia",
        "pedas", "manis", "gurih", "spesial", "mini", "KW", "kw",
    }
    tokens = [k for k in teks.split() if k not in kata_buang]
    return " ".join(tokens).strip()


def _request_wikimedia_search(query, limit=15):
    params = {
        "action": "query",
        "generator": "search",
        "gsrsearch": query,
        "gsrnamespace": 6,
        "gsrlimit": limit,
        "prop": "imageinfo",
        "iiprop": "url|size|extmetadata",
        "iiurlwidth": 1000,
        "format": "json",
    }
    headers = {
        "User-Agent": "RasaNusaAI/1.0 (student culinary app)"
    }
    resp = requests.get(
        "https://commons.wikimedia.org/w/api.php",
        params=params,
        headers=headers,
        timeout=(5, 15),
    )
    resp.raise_for_status()
    return resp.json().get("query", {}).get("pages", {})


@st.cache_data(ttl=604800, show_spinner=False)
def cari_foto_wikimedia_by_nama(nama_resep, konteks="Indonesia"):
    bersih = _normalisasi_nama_resep(nama_resep) or str(nama_resep or "").strip()
    if not bersih:
        return None

    queries = [
        f"{bersih} {konteks}".strip(),
        f"{bersih} food",
        bersih,
    ]

    kandidat = []
    seen_urls = set()

    for q in queries:
        try:
            pages = _request_wikimedia_search(q, limit=12)
        except (requests.RequestException, ValueError, TypeError):
            continue

        for page in pages.values():
            title = page.get("title", "")
            image_info = page.get("imageinfo") or []
            if not image_info:
                continue

            info = image_info[0]
            mime = info.get("mime", "")
            if not mime.startswith("image/") or mime == "image/svg+xml":
                continue

            width = int(info.get("width") or 0)
            height = int(info.get("height") or 0)
            if min(width, height) < 200:
                continue

            judul_lower = title.lower()
            if any(bad in judul_lower for bad in ("logo", "map", "flag", "coat_of_arms", "diagram", "poster")):
                continue

            url = info.get("thumburl") or info.get("url")
            if not url or url in seen_urls:
                continue
            seen_urls.add(url)

            tokens = [t for t in bersih.split() if len(t) > 2]
            cocok = sum(1 for t in tokens if t in judul_lower)
            skor = cocok * 20 + (10 if q == queries[0] else 0) + min(width, height) / 1000

            meta = info.get("extmetadata") or {}
            creator = bersihkan_html((meta.get("Artist") or {}).get("value", ""))
            license_name = bersihkan_html((meta.get("LicenseShortName") or {}).get("value", "Wikimedia"))
            license_url = (meta.get("LicenseUrl") or {}).get("value", "")
            source_url = info.get("descriptionurl") or "https://commons.wikimedia.org/"

            kandidat.append({
                "url": url,
                "judul": title.replace("File:", ""),
                "fotografer": creator or "Tidak diketahui",
                "lisensi": license_name,
                "lisensi_url": license_url,
                "sumber": source_url,
                "lebar": width,
                "tinggi": height,
                "provider": "Wikimedia Commons",
                "skor": skor,
            })

        if kandidat:
            break

    if not kandidat:
        return None

    kandidat.sort(key=lambda x: x["skor"], reverse=True)
    return kandidat[0]


def cari_foto_kuliner(nama_makanan, konteks="Indonesia", kategori=""):
    nama_bersih = bersihkan_judul(nama_makanan)
    kunci_manual = _normalisasi_nama_resep(nama_bersih)

    # 1. Cek mapping manual per nama resep dulu
    for key_m, url_m in FOTO_RESEP_MANUAL.items():
        if key_m in kunci_manual:
            return {
                "url": url_m,
                "judul": nama_bersih,
                "fotografer": "Manual",
                "lisensi": "Custom",
                "lisensi_url": "",
                "sumber": url_m,
                "lebar": 0,
                "tinggi": 0,
                "provider": "Manual",
            }

    # 2. Cari foto sesuai nama resep di Wikimedia Commons
    foto = cari_foto_wikimedia_by_nama(nama_bersih, konteks=konteks)
    if foto:
        return foto

    # 3. Fallback unik per nama resep (bukan 1 foto yang sama untuk semua)
    seed_url = (
        "https://source.unsplash.com/1000x667/?"
        + urllib.parse.quote(f"{kunci_manual or nama_bersih},indonesian food")
    )
    # Jika source.unsplash tidak aktif di jaringanmu, pakai kategori fallback
    url_kategori = foto_fallback_kategori(nama_bersih, kategori)
    return {
        "url": url_kategori,
        "judul": nama_bersih or "Kuliner Nusantara",
        "fotografer": "Unsplash",
        "lisensi": "Unsplash License",
        "lisensi_url": "https://unsplash.com/license",
        "sumber": seed_url,
        "lebar": 1000,
        "tinggi": 667,
        "provider": "Fallback Kategori",
    }

def tampilkan_foto(nama_makanan, konteks="Indonesia", width=None, kategori=""):
    foto = cari_foto_kuliner(nama_makanan, konteks, kategori=kategori)

# ============================================================
# 5. DATABASE DAN TAMPILAN RESEP
# ============================================================

def escape_like(teks):
    return (
        str(teks)
        .replace("\\", "\\\\")
        .replace("%", "\\%")
        .replace("_", "\\_")
    )


def cari_resep_database(keyword):
    kata = f"%{escape_like(keyword)}%"

    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT recipe_id, Title, Ingredients, Steps, Category
            FROM recipes
            WHERE Title LIKE ? ESCAPE '\\'
               OR Ingredients LIKE ? ESCAPE '\\'
               OR recipe_text LIKE ? ESCAPE '\\'
            LIMIT 100
            """,
            (kata, kata, kata),
        )
        hasil = cursor.fetchall()

    return rapikan_daftar_resep(hasil)


def tampilkan_resep(resep):
    judul_bersih = bersihkan_judul(ambil_kolom_resep(resep, 1, ""))
    st.markdown(f"### {judul_bersih}")
    tampilkan_foto(judul_bersih)
    st.caption(f"Kategori: {ambil_kolom_resep(resep, 4, '-')}")
    st.markdown("**Bahan-bahan:**")
    st.write(ambil_kolom_resep(resep, 2, "-"))
    st.markdown("**Langkah memasak:**")
    st.write(ambil_kolom_resep(resep, 3, "-"))
    st.divider()


# ============================================================
# 6. SIDEBAR NAVIGASI
# ============================================================

with st.sidebar:
    st.markdown(
        textwrap.dedent(
            """
            <div style="padding:10px 5px 20px 5px;">
                <div style="font-size:10px; letter-spacing:3px; color:#e8c9aa; font-weight:700;">
                    INDONESIAN CULINARY
                </div>
                <h2 style="color:#fff7ed; margin:12px 0;">
                    RasaNusa AI
                </h2>
                <p style="font-size:12px; color:#f1dfce;">
                    Asisten kuliner Nusantara
                </p>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )
    st.divider()

    halaman = st.radio(
        "MENU UTAMA",
        [
            "Chatbot AI",
            "Hitung Porsi",
            "Variasi Resep",
            "Tentang",
        ],
        index=0,
        key="menu_navigasi",
    )

    st.divider()
    st.caption("Temukan inspirasi masakan dan jelajahi kekayaan rasa Indonesia.")


# ============================================================
# 7. HEADER UTAMA
# ============================================================

kolom_teks, kolom_foto = st.columns([1.35, 1], gap="large")

with kolom_teks:
    st.markdown(
        textwrap.dedent(
            """
            <div class="hero">
                <div class="hero-kicker">
                    INDONESIAN CULINARY ASSISTANT
                </div>
                <h1>RasaNusa AI</h1>
                <p>
                    Temukan inspirasi masakan, kenali kuliner Nusantara,
                    dan olah bahan makanan yang tersedia di rumah.
                </p>
                <p>
                    <b>Satu tempat untuk menjelajahi rasa Indonesia.</b>
                </p>
            </div>
            """
        ),
        unsafe_allow_html=True,
    )

with kolom_foto:
    st.image(
        "https://images.unsplash.com/photo-1547592180-85f173990554?auto=format&fit=crop&w=1000&q=85",
        use_container_width=True,
    )


# ============================================================
# 8. CHATBOT AI
# ============================================================

if halaman == "Chatbot AI":
    st.markdown("## Selamat datang di RasaNusa AI")
    st.markdown(
        """
        <div class="chat-intro">
            <b>Halo! Ada yang ingin kamu masak hari ini?</b><br>
            Ceritakan bahan yang kamu punya atau tanyakan apa saja
            seputar resep dan kuliner Indonesia.
            <br><br>
            <i>Contoh: Aku punya telur, tepung, dan wortel. Bisa masak apa?</i>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if "riwayat_chat" not in st.session_state:
        st.session_state.riwayat_chat = []

    for pesan in st.session_state.riwayat_chat:
        with st.chat_message(pesan["role"]):
            st.markdown(pesan["content"])

    pertanyaan = st.chat_input("Tanyakan sesuatu tentang resep dan kuliner...")

    if pertanyaan:
        st.session_state.riwayat_chat.append({"role": "user", "content": pertanyaan})
        with st.chat_message("user"):
            st.markdown(pertanyaan)

        with st.chat_message("assistant"):
            with st.spinner("RasaNusa AI sedang menyiapkan jawaban..."):
                riwayat = st.session_state.riwayat_chat[:-1]
                jawaban = kirim_pesan_chatbot(pertanyaan, riwayat)
                st.markdown(jawaban)

        st.session_state.riwayat_chat.append({"role": "assistant", "content": jawaban})

    if st.session_state.riwayat_chat and st.button("Hapus Percakapan", key="hapus_chat_utama"):
        st.session_state.riwayat_chat = []
        st.rerun()


# ============================================================
# 9. CARI RESEP
# ============================================================

elif halaman == "Cari Resep":
    st.header("Cari Resep")
    st.write("Cari resep berdasarkan nama makanan atau bahan.")

    keyword_resep = st.text_input(
        "Masukkan nama makanan atau bahan:",
        placeholder="Contoh: ayam, rendang, telur",
        key="keyword_resep",
    )

    if st.button("Cari Resep", key="btn_cari_resep", type="primary"):
        if keyword_resep.strip():
            st.session_state["hasil_cari_resep"] = cari_resep_database(keyword_resep.strip())
        else:
            st.warning("Masukkan kata kunci terlebih dahulu.")

    hasil = st.session_state.get("hasil_cari_resep")
    if hasil is not None:
        if hasil:
            st.success(f"Ditemukan {len(hasil)} resep.")
            for resep in hasil:
                with st.container():
                    tampilkan_resep(resep)
        else:
            st.warning("Resep tidak ditemukan. Coba kata kunci lain.")


# ============================================================
# 10. COCOKKAN BAHAN
# ============================================================

elif halaman == "Cocokkan Bahan":
    st.header("Cocokkan Bahan")
    st.write("Masukkan bahan yang tersedia. RasaNusa AI akan mencari resep yang cocok.")

    bahan_input = st.text_input(
        "Masukkan bahan yang kamu punya:",
        placeholder="Contoh: ayam, telur, wortel",
        key="input_bahan_cocok",
    )

    if st.button("Cari Resep yang Cocok", key="btn_cocokkan_bahan", type="primary"):
        if bahan_input.strip():
            daftar_bahan = [b.strip() for b in bahan_input.split(",") if b.strip()]
            hasil = matcher.cari_resep_berdasarkan_bahan(daftar_bahan)

            hasil_unik = []
            judul_ditemukan = set()
            for item in hasil or []:
                resep = item.get("data")
                if not resep_boleh_tampil(resep):
                    continue
                kunci = kunci_judul(ambil_kolom_resep(resep, 1, ""))
                if kunci and kunci not in judul_ditemukan:
                    judul_ditemukan.add(kunci)
                    hasil_unik.append(item)

            st.session_state["hasil_cocok_bahan"] = hasil_unik
        else:
            st.warning("Masukkan minimal satu bahan terlebih dahulu.")

    hasil_unik = st.session_state.get("hasil_cocok_bahan")
    if hasil_unik is not None:
        if hasil_unik:
            st.success(f"Ditemukan {len(hasil_unik)} resep yang cocok.")
            for item in hasil_unik:
                resep = item["data"]
                judul_bersih = bersihkan_judul(ambil_kolom_resep(resep, 1, ""))
                with st.expander(judul_bersih):
                    tampilkan_foto(judul_bersih)
                    st.write(f"**Kategori:** {ambil_kolom_resep(resep, 4, '-')}")
                    st.write(f"**Jumlah bahan yang cocok:** {item.get('jumlah_cocok', 0)}")
                    st.write(f"**Bahan yang cocok:** {', '.join(item.get('bahan_cocok', []))}")
                    st.markdown("**Semua bahan:**")
                    st.write(ambil_kolom_resep(resep, 2, "-"))
                    st.markdown("**Langkah memasak:**")
                    st.write(ambil_kolom_resep(resep, 3, "-"))
        else:
            st.warning("Belum ditemukan resep yang cocok dengan bahan tersebut.")


# ============================================================
# 11. PENGGANTI BAHAN
# ============================================================

elif halaman == "Pengganti Bahan":
    st.header("Pengganti Bahan")
    st.write("Temukan alternatif bahan masakan apabila bahan utama tidak tersedia.")

    daftar_substitusi = list(getattr(substitution, "substitusi_bahan", {}).keys())
    if daftar_substitusi:
        bahan_pilihan = st.selectbox(
            "Pilih bahan yang ingin diganti:",
            daftar_substitusi,
            key="pilihan_bahan_pengganti",
        )

        if st.button("Cari Pengganti Bahan", key="btn_substitusi", type="primary"):
            st.session_state["hasil_substitusi"] = substitution.cari_substitusi(bahan_pilihan)

        hasil_substitusi = st.session_state.get("hasil_substitusi")
        if hasil_substitusi is not None:
            if hasil_substitusi:
                st.success(f"Alternatif pengganti untuk {bahan_pilihan}:")
                for nomor, item in enumerate(hasil_substitusi, start=1):
                    st.markdown(f"### {nomor}. {item['bahan']}")
                    st.write(f"**Takaran:** {item['takaran']}")
                    st.write(f"**Catatan:** {item['catatan']}")
                    st.divider()
            else:
                st.info("Belum ada alternatif pengganti untuk bahan ini.")
    else:
        st.info("Daftar bahan pengganti belum tersedia.")


# ============================================================
# 12. HITUNG PORSI
# ============================================================

elif halaman == "Hitung Porsi":
    st.header("Hitung Porsi")
    st.write("Sesuaikan jumlah bahan masakan berdasarkan jumlah porsi yang ingin dibuat.")

    keyword_porsi = st.text_input(
        "Cari resep yang ingin dihitung:",
        placeholder="Contoh: ayam goreng",
        key="input_cari_porsi",
    )

    if st.button("Cari Resep", key="btn_cari_porsi", type="primary"):
        if keyword_porsi.strip():
            st.session_state["hasil_porsi"] = rapikan_daftar_resep(
                portion.cari_resep(keyword_porsi.strip())
            )
        else:
            st.warning("Masukkan nama resep terlebih dahulu.")

    hasil_porsi = st.session_state.get("hasil_porsi")
    if hasil_porsi:
        pilihan_porsi = st.selectbox(
            "Pilih resep:",
            hasil_porsi,
            format_func=lambda x: bersihkan_judul(ambil_kolom_resep(x, 1, "")),
            key="pilihan_resep_porsi",
        )
        porsi_asli = st.number_input(
            "Jumlah porsi pada resep asli:",
            min_value=1,
            value=2,
            step=1,
            key="porsi_asli",
        )
        porsi_baru = st.number_input(
            "Jumlah porsi yang diinginkan:",
            min_value=1,
            value=4,
            step=1,
            key="porsi_baru",
        )

        if st.button("Hitung Takaran Bahan", key="btn_hitung_porsi", type="primary"):
            hasil_hitungan = portion.hitung_porsi(
                ambil_kolom_resep(pilihan_porsi, 2, ""),
                porsi_asli,
                porsi_baru,
            )
            st.success("Takaran bahan berhasil disesuaikan!")
            st.markdown("### Hasil Penyesuaian Bahan")
            st.write(hasil_hitungan)
    elif hasil_porsi == []:
        st.warning("Resep tidak ditemukan. Coba kata kunci lain.")


# ============================================================
# 13. VARIASI RESEP
# ============================================================

elif halaman == "Variasi Resep":
    st.header("Variasi Resep")
    st.write("Temukan rekomendasi resep lain yang memiliki kemiripan dengan resep pilihanmu.")

    keyword_variasi = st.text_input(
        "Cari resep utama:",
        placeholder="Contoh: opor ayam",
        key="input_variasi",
    )

    if st.button("Cari Resep Utama", key="btn_cari_variasi", type="primary"):
        if keyword_variasi.strip():
            st.session_state["hasil_variasi"] = rapikan_daftar_resep(
                variation.cari_resep(keyword_variasi.strip())
            )
            st.session_state.pop("rekomendasi_variasi", None)
        else:
            st.warning("Masukkan nama resep terlebih dahulu.")

    hasil_variasi = st.session_state.get("hasil_variasi")
    if hasil_variasi:
        resep_dipilih = st.selectbox(
            "Pilih resep utama:",
            hasil_variasi,
            format_func=lambda x: bersihkan_judul(ambil_kolom_resep(x, 1, "")),
            key="pilihan_resep_variasi",
        )

        if st.button("Cari Rekomendasi Variasi", key="btn_rekomendasi_variasi", type="primary"):
            st.session_state["rekomendasi_variasi"] = variation.cari_rekomendasi(
                ambil_kolom_resep(resep_dipilih, 0)
            )
    elif hasil_variasi == []:
        st.warning("Resep tidak ditemukan. Coba kata kunci lain.")

    rekomendasi = st.session_state.get("rekomendasi_variasi")
    if rekomendasi:
        st.markdown("### Rekomendasi Resep")
        rekomendasi_unik = []
        judul_rekomendasi = set()

        for item in rekomendasi:
            resep = item.get("data")
            if not resep_boleh_tampil(resep):
                continue
            kunci = kunci_judul(ambil_kolom_resep(resep, 1, ""))
            if kunci and kunci not in judul_rekomendasi:
                judul_rekomendasi.add(kunci)
                rekomendasi_unik.append(item)

        for nomor, item in enumerate(rekomendasi_unik, start=1):
            resep = item["data"]
            judul_bersih = bersihkan_judul(ambil_kolom_resep(resep, 1, ""))
            kategori = ambil_kolom_resep(resep, 4) or ambil_kolom_resep(resep, 3, "-")
            with st.expander(f"{nomor}. {judul_bersih}"):
                tampilkan_foto(judul_bersih)
                st.write(f"**Kategori:** {kategori}")
                st.write(f"**Skor kemiripan:** {item.get('skor', '-')}")
                st.write("**Bahan yang cocok:**")
                st.write(", ".join(item.get("bahan_cocok", [])))
                st.write("**Bahan-bahan resep:**")
                st.write(ambil_kolom_resep(resep, 2, "-"))


# ============================================================
# 14. JELAJAH KULINER
# ============================================================

elif halaman == "Jelajah Kuliner":
    st.header("Jelajah Kuliner Indonesia")
    st.write(
        "Jelajahi makanan khas dari berbagai provinsi "
        "di Indonesia beserta foto dan resep yang tersedia."
    )

    kuliner_daerah = getattr(culinary, "kuliner_daerah", {})
    daftar_provinsi = list(kuliner_daerah.keys())

    if daftar_provinsi:
        provinsi_dipilih = st.selectbox(
            "Pilih provinsi:",
            daftar_provinsi,
            key="pilihan_provinsi",
        )
        daftar_makanan = kuliner_daerah[provinsi_dipilih]

        makanan_unik = []
        nama_makanan_ditemukan = set()
        for makanan in daftar_makanan or []:
            kunci = kunci_judul(makanan.get("nama", ""))
            if kunci and kunci not in nama_makanan_ditemukan:
                nama_makanan_ditemukan.add(kunci)
                makanan_unik.append(makanan)

        st.markdown(f"### Kuliner Khas {provinsi_dipilih}")
        st.write(
            f"Terdapat {len(makanan_unik)} referensi "
            f"makanan khas {provinsi_dipilih}."
        )

        for makanan in makanan_unik:
            nama_makanan = makanan["nama"]
            with st.container():
                st.markdown(f"### {bersihkan_judul(nama_makanan)}")
                tampilkan_foto(nama_makanan, konteks=provinsi_dipilih)

                hasil_resep_daerah = rapikan_daftar_resep(
                    culinary.cari_resep_daerah(makanan["keyword"])
                )
                if hasil_resep_daerah:
                    st.success(f"Ditemukan {len(hasil_resep_daerah)} resep terkait.")
                    for resep in hasil_resep_daerah:
                        with st.expander(bersihkan_judul(ambil_kolom_resep(resep, 1, ""))):
                            tampilkan_foto(
                                ambil_kolom_resep(resep, 1, ""),
                                konteks=provinsi_dipilih,
                                kategori=str(ambil_kolom_resep(resep, 4, "")),
                            )
                            st.write(f"**Kategori:** {ambil_kolom_resep(resep, 4, '-')}")
                            st.markdown("**Bahan-bahan:**")
                            st.write(ambil_kolom_resep(resep, 2, "-"))
                            st.markdown("**Langkah memasak:**")
                            st.write(ambil_kolom_resep(resep, 3, "-"))
    else:
        st.info("Data kuliner daerah belum tersedia.")

# ============================================================
# 15. TENTANG
# ============================================================

elif halaman == "Tentang":
    st.header("Tentang RasaNusa AI")

    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown(
            """
            <div class="info-card">
                <h3>Chatbot AI</h3>
                <p>Asisten percakapan kuliner Nusantara untuk rekomendasi masakan dan tanya jawab resep.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            """
            <div class="info-card">
                <h3>Hitung Porsi</h3>
                <p>Penyesuaian takaran bahan masakan otomatis sesuai jumlah porsi yang diinginkan.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col3:
        st.markdown(
            """
            <div class="info-card">
                <h3>Variasi Resep</h3>
                <p>Rekomendasi variasi resep terkait beserta referensi foto masakan.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("### Informasi Proyek")
    st.markdown(
        """
        <div class="info-card">
            <p><b>Nama project:</b> RasaNusa AI</p>
            <p><b>Anggota:</b> Aulia Neysyabilla dan Raysa Sari Dewi</p>
            <p><b>Dosen pembimbing:</b> Muhammad Riza Iqbal</p>
            <p><b>Mata kuliah:</b> Proyek 3AIDA2</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

# ============================================================
# 16. FOOTER
# ============================================================

st.markdown(
    """
    <div class="footer">
        <h3>RasaNusa AI</h3>
        <p>Eksplorasi resep dan kuliner Nusantara.</p>
    </div>
    """,
    unsafe_allow_html=True,
)