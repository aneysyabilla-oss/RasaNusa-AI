import streamlit as st
import sqlite3
import os
import sys
import re
import requests
import unicodedata
import html

# ==========================================
# 1. KONFIGURASI PROJECT
# ==========================================

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))

DB_PATH = os.path.join(
    ROOT_DIR,
    "database",
    "rasanusa.db"
)

if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from src.tools import ingredient_matcher as matcher
from src.tools import ingredient_substitution as substitution
from src.tools import portion_calculator as portion
from src.tools import recipe_variation as variation
from src.services import culinary_explorer as culinary

matcher.db_path = DB_PATH
portion.db_path = DB_PATH
variation.db_path = DB_PATH
culinary.db_path = DB_PATH


# ==========================================
# 2. KONFIGURASI STREAMLIT
# ==========================================

st.set_page_config(
    page_title="RasaNusa AI",
    page_icon="🍲",
    layout="wide"
)

st.markdown("""
<style>
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    h1, h2, h3 {
        color: #713f24;
    }

    div[data-testid="stTabs"] button {
        font-weight: 600;
    }

    div[data-testid="stExpander"] {
        border-radius: 12px;
    }

    div[data-testid="stVerticalBlockBorderWrapper"] {
        border-radius: 15px;
    }
</style>
""", unsafe_allow_html=True)


# ==========================================
# 3. FUNGSI MEMBERSIHKAN JUDUL
# ==========================================

def bersihkan_judul(judul):
    judul = str(judul).strip()

    judul = re.sub(
        r"^\s*\d+\s*[.)\-:]\s*|^\s*\d+\s+",
        "",
        judul
    )

    judul = re.sub(
        r"\s*#[\w-]+",
        "",
        judul
    )

    judul = re.sub(
        r"\s*\([^()]*\)\s*$",
        "",
        judul
    )

    judul = re.sub(
        r"\s*\[[^\]]*\]\s*$",
        "",
        judul
    )

    judul = "".join(
        karakter
        for karakter in judul
        if unicodedata.category(karakter)
        not in ("So", "Sk", "Cf")
        and karakter != "\ufe0f"
    )

    judul = re.sub(
        r"[.\s…]+$",
        "",
        judul
    )

    return re.sub(r"\s+", " ", judul).strip()


def resep_boleh_tampil(resep):
    judul = str(resep[1]).lower()

    if "lunchboxset" in judul:
        return False

    return True


# ==========================================
# 4. PENCARIAN FOTO MAKANAN OTOMATIS
# ==========================================

KATA_DILARANG = [
    "cart",
    "gerobak",
    "vendor",
    "seller",
    "food stall",
    "street stall",
    "market stall",
    "food truck",
    "kiosk",
    "booth",
    "poster",
    "logo",
    "illustration",
    "drawing",
    "painting",
    "menu board"
]


def bersihkan_html(teks):
    teks = html.unescape(str(teks or ""))
    teks = re.sub(r"<[^>]+>", " ", teks)
    return re.sub(r"\s+", " ", teks).strip()


def token_makanan(nama):
    kata = re.findall(
        r"[a-z0-9]+",
        str(nama).lower()
    )

    kata_umum = {
        "makanan",
        "masakan",
        "indonesia",
        "indonesian",
        "traditional",
        "food",
        "dish",
        "close",
        "up",
        "photo",
        "photography",
        "khas",
        "daerah"
    }

    return [
        item for item in kata
        if item not in kata_umum
    ]


def skor_foto(
    nama_makanan,
    judul,
    tag_text="",
    width=0,
    height=0
):
    teks_judul = bersihkan_html(judul).lower()

    teks_lengkap = (
        teks_judul + " " +
        bersihkan_html(tag_text).lower()
    )

    if any(
        kata in teks_lengkap
        for kata in KATA_DILARANG
    ):
        return -1

    width = int(width or 0)
    height = int(height or 0)

    if max(width, height) < 400:
        return -1

    token = token_makanan(nama_makanan)

    if not token:
        return -1

    cocok_judul = sum(
        1 for kata in token
        if kata in teks_judul
    )

    cocok_total = sum(
        1 for kata in token
        if kata in teks_lengkap
    )

    if cocok_total < 1:
        return -1

    skor = (
        cocok_judul * 12
        + cocok_total * 5
    )

    if min(width, height) >= 600:
        skor += 2

    if min(width, height) >= 900:
        skor += 2

    return skor


# ==========================================
# 5. MENCARI FOTO DARI OPENVERSE
# ==========================================

def cari_foto_openverse(nama_makanan, konteks="Indonesia"):

    query = (
        f"{nama_makanan} {konteks} Indonesian food"
    )

    params = {
        "q": query,
        "category": "photograph",
        "mature": "false",
        "filter_dead": "true",
        "page_size": 20
    }

    headers = {
        "User-Agent": "RasaNusaAI/1.0 educational project"
    }

    try:
        response = requests.get(
            "https://api.openverse.org/v1/images/",
            params=params,
            headers=headers,
            timeout=15
        )

        response.raise_for_status()
        data = response.json()

        kandidat = []

        for item in data.get("results", []):

            title = item.get("title", "")

            tags = " ".join(
                str(tag.get("name", ""))
                if isinstance(tag, dict)
                else str(tag)
                for tag in item.get("tags", [])
            )

            width = int(item.get("width") or 0)
            height = int(item.get("height") or 0)

            skor = skor_foto(
                nama_makanan,
                title,
                tags,
                width,
                height
            )

            if skor < 0:
                continue

            image_url = (
                item.get("thumbnail")
                or item.get("thumbnail_url")
                or item.get("url")
            )

            if not image_url:
                continue

            kandidat.append({
                "url": image_url,
                "judul": title,
                "fotografer": item.get(
                    "creator",
                    "Tidak diketahui"
                ),
                "lisensi": item.get(
                    "license",
                    "Tidak diketahui"
                ),
                "lisensi_url": item.get("license_url"),
                "sumber": item.get("foreign_landing_url"),
                "skor": skor,
                "lebar": width,
                "tinggi": height,
                "provider": "Openverse"
            })

        if kandidat:
            kandidat.sort(
                key=lambda x: x["skor"],
                reverse=True
            )

            return kandidat[0]

    except (
        requests.RequestException,
        ValueError,
        TypeError,
        KeyError
    ):
        pass

    return None


# ==========================================
# 6. FALLBACK WIKIMEDIA COMMONS
# ==========================================

def cari_foto_wikimedia(nama_makanan, konteks="Indonesia"):

    query = (
        f'"{nama_makanan}" {konteks} food'
    )

    params = {
        "action": "query",
        "generator": "search",
        "gsrsearch": query,
        "gsrnamespace": 6,
        "gsrlimit": 30,
        "prop": "imageinfo",
        "iiprop": "url|size|extmetadata",
        "iiurlwidth": 900,
        "format": "json"
    }

    headers = {
        "User-Agent": "RasaNusaAI/1.0 educational project"
    }

    try:
        response = requests.get(
            "https://commons.wikimedia.org/w/api.php",
            params=params,
            headers=headers,
            timeout=15
        )

        response.raise_for_status()

        data = response.json()

        pages = data.get(
            "query", {}
        ).get("pages", {})

        kandidat = []

        for page in pages.values():

            title = page.get("title", "")

            image_info = page.get("imageinfo", [])

            if not image_info:
                continue

            info = image_info[0]

            mime = info.get("mime", "")

            if (
                not mime.startswith("image/")
                or mime == "image/svg+xml"
            ):
                continue

            width = int(info.get("width") or 0)
            height = int(info.get("height") or 0)

            metadata = info.get("extmetadata", {})

            description = bersihkan_html(
                metadata.get(
                    "ImageDescription", {}
                ).get("value", "")
            )

            skor = skor_foto(
                nama_makanan,
                title,
                description,
                width,
                height
            )

            if skor < 0:
                continue

            image_url = (
                info.get("thumburl")
                or info.get("url")
            )

            if not image_url:
                continue

            creator = bersihkan_html(
                metadata.get(
                    "Artist", {}
                ).get("value", "")
            )

            license_name = bersihkan_html(
                metadata.get(
                    "LicenseShortName", {}
                ).get("value", "Tidak diketahui")
            )

            license_url = metadata.get(
                "LicenseUrl", {}
            ).get("value", ""
            )

            source_url = (
                info.get("descriptionurl")
                or "https://commons.wikimedia.org/"
            )

            kandidat.append({
                "url": image_url,
                "judul": title.replace("File:", ""),
                "fotografer": creator or "Tidak diketahui",
                "lisensi": license_name,
                "lisensi_url": license_url,
                "sumber": source_url,
                "skor": skor,
                "lebar": width,
                "tinggi": height,
                "provider": "Wikimedia Commons"
            })

        if kandidat:
            kandidat.sort(
                key=lambda x: x["skor"],
                reverse=True
            )

            return kandidat[0]

    except (
        requests.RequestException,
        ValueError,
        TypeError,
        KeyError
    ):
        pass

    return None


# ==========================================
# 7. FUNGSI UTAMA FOTO
# ==========================================

@st.cache_data(ttl=3600, show_spinner=False)
def cari_foto_kuliner(nama_makanan, konteks="Indonesia"):

    nama_makanan = bersihkan_judul(nama_makanan)

    if not nama_makanan:
        return None

    foto = cari_foto_openverse(
        nama_makanan,
        konteks
    )

    if foto:
        return foto

    foto = cari_foto_wikimedia(
        nama_makanan,
        konteks
    )

    return foto


def tampilkan_foto(
    nama_makanan,
    konteks="Indonesia",
    width=None
):

    foto = cari_foto_kuliner(
        nama_makanan,
        konteks
    )

    if not foto:
        st.caption(
            "Foto makanan belum tersedia untuk hidangan ini."
        )
        return False

    try:
        if width is None:
            st.image(
                foto["url"],
                caption=nama_makanan,
                use_container_width=True
            )
        else:
            st.image(
                foto["url"],
                caption=nama_makanan,
                width=width
            )

    except Exception:
        st.caption(
            "Foto makanan gagal dimuat. Silakan coba lagi."
        )
        return False

    st.caption(
        f"Foto: {foto['judul']} | "
        f"Fotografer: {foto['fotografer']} | "
        f"Sumber: {foto['provider']}"
    )

    if foto.get("sumber"):
        st.markdown(
            f"[Lihat sumber foto]({foto['sumber']})"
        )

    if foto.get("lisensi_url"):
        st.markdown(
            f"[Lihat lisensi foto: {foto['lisensi']}]"
            f"({foto['lisensi_url']})"
        )
    elif foto.get("lisensi"):
        st.caption(
            f"Lisensi: {foto['lisensi']}"
        )

    return True


# ==========================================
# 8. FUNGSI DATABASE
# ==========================================

def cari_resep_database(keyword):

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT recipe_id, Title, Ingredients, Steps, Category
            FROM recipes
            WHERE (
                LOWER(Title) LIKE ?
                OR LOWER(Ingredients) LIKE ?
            )
            AND LOWER(Title) NOT LIKE '%lunchboxset%'
            LIMIT 20
        """, (
            f"%{keyword.lower()}%",
            f"%{keyword.lower()}%"
        ))

        hasil = cursor.fetchall()

    finally:
        conn.close()

    return [
        resep for resep in hasil
        if resep_boleh_tampil(resep)
    ]


# ==========================================
# 9. MENAMPILKAN DETAIL RESEP
# ==========================================

def tampilkan_resep(resep, konteks="Indonesia"):

    judul = bersihkan_judul(resep[1])

    with st.expander(f"🍲 {judul}"):

        tampilkan_foto(
            judul,
            konteks=konteks
        )

        st.write("**ID Resep:**", resep[0])
        st.write("**Kategori:**", resep[4])

        st.write("**Bahan-bahan:**")
        st.text(resep[2])

        st.write("**Langkah memasak:**")
        st.write(resep[3])


# ==========================================
# 10. MEMERIKSA DATABASE
# ==========================================

if not os.path.exists(DB_PATH):
    st.error("Database RasaNusa AI tidak ditemukan.")
    st.stop()


# ==========================================
# 11. HEADER / HALAMAN UTAMA
# ==========================================

kolom_teks, kolom_foto = st.columns([1.2, 1])

with kolom_teks:

    st.title("🍲 RasaNusa AI")

    st.subheader(
        "Asisten Resep Nusantara Berbasis AI"
    )

    st.write(
        "Jelajahi kekayaan kuliner Indonesia "
        "melalui satu aplikasi."
    )

    st.write(
        "Cari resep makanan, temukan alternatif "
        "bahan, atur jumlah porsi, dan jelajahi "
        "makanan khas dari berbagai daerah Indonesia."
    )

with kolom_foto:

    HERO_IMAGE = (
        "https://images.pexels.com/photos/37065217/"
        "pexels-photo-37065217.jpeg"
        "?cs=srgb&dl=pexels-tiya-nh-2160713870-37065217.jpg&fm=jpg"
    )

    st.image(
        HERO_IMAGE,
        caption="Ragam hidangan Nusantara | Foto: Tiya Nh / Pexels",
        use_container_width=True
    )

st.divider()


# ==========================================
# 12. MENU UTAMA
# ==========================================

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "🔍 Cari Resep",
    "🥕 Cocokkan Bahan",
    "🔄 Pengganti Bahan",
    "🍽️ Hitung Porsi",
    "✨ Variasi Resep",
    "🗺️ Jelajah Kuliner"
])


# ==========================================
# FITUR 1: PENCARIAN RESEP
# ==========================================

with tab1:

    st.header("🔍 Pencarian Resep")

    st.write(
        "Cari resep berdasarkan nama makanan "
        "atau bahan yang digunakan."
    )

    keyword = st.text_input(
        "Masukkan nama resep atau bahan:",
        placeholder="Contoh: rendang, ayam, pempek",
        key="recipe_search_input"
    )

    if st.button(
        "Cari Resep",
        key="btn_recipe_search"
    ):

        if keyword.strip():

            hasil = cari_resep_database(keyword)

            if hasil:

                st.success(
                    f"Ditemukan {len(hasil)} resep."
                )

                for resep in hasil:

                    judul = bersihkan_judul(resep[1])

                    with st.container(border=True):

                        st.subheader(judul)

                        tampilkan_foto(judul)

                        st.write(
                            "**Kategori:**",
                            resep[4]
                        )

                        with st.expander(
                            "Lihat bahan dan cara memasak"
                        ):

                            st.write("**Bahan-bahan:**")
                            st.text(resep[2])

                            st.write("**Langkah memasak:**")
                            st.write(resep[3])

            else:
                st.warning("Resep tidak ditemukan.")

        else:
            st.warning(
                "Masukkan kata kunci terlebih dahulu."
            )


# ==========================================
# FITUR 2: PENCOCOKAN BAHAN
# ==========================================

with tab2:

    st.header("🥕 Pencocokan Bahan")

    st.write(
        "Temukan inspirasi masakan berdasarkan "
        "bahan yang tersedia di rumah."
    )

    bahan_input = st.text_input(
        "Masukkan bahan yang tersedia:",
        placeholder="Contoh: ayam, telur, wortel",
        key="matcher_input"
    )

    st.caption(
        "Pisahkan setiap bahan menggunakan tanda koma."
    )

    if st.button(
        "Cari Resep Berdasarkan Bahan",
        key="btn_matcher"
    ):

        if bahan_input.strip():

            daftar_bahan = bahan_input.split(",")

            hasil = matcher.cari_resep_berdasarkan_bahan(
                daftar_bahan
            )

            hasil = [
                item for item in hasil
                if resep_boleh_tampil(item["data"])
            ]

            if hasil:

                st.success(
                    f"Ditemukan {len(hasil)} rekomendasi resep."
                )

                for nomor, item in enumerate(
                    hasil,
                    start=1
                ):

                    resep = item["data"]
                    judul = bersihkan_judul(resep[1])

                    with st.container(border=True):

                        st.subheader(
                            f"{nomor}. {judul}"
                        )

                        tampilkan_foto(judul)

                        st.write(
                            "**Kategori:**",
                            resep[4]
                        )

                        st.write(
                            "**Jumlah bahan cocok:**",
                            item["jumlah_cocok"]
                        )

                        st.write(
                            "**Bahan yang cocok:**",
                            ", ".join(item["bahan_cocok"])
                        )

                        with st.expander(
                            "Lihat bahan dan cara memasak"
                        ):

                            st.text(resep[2])
                            st.write(resep[3])

            else:
                st.warning(
                    "Tidak ditemukan resep yang cocok."
                )

        else:
            st.warning(
                "Masukkan minimal satu bahan."
            )


# ==========================================
# FITUR 3: PENGGANTI BAHAN
# ==========================================

with tab3:

    st.header("🔄 Pengganti Bahan")

    st.write(
        "Temukan alternatif bahan jika bahan "
        "yang dibutuhkan tidak tersedia."
    )

    daftar_substitusi = list(
        substitution.substitusi_bahan.keys()
    )

    bahan_pilihan = st.selectbox(
        "Pilih bahan yang ingin diganti:",
        daftar_substitusi,
        key="substitution_choice"
    )

    if st.button(
        "Cari Alternatif Bahan",
        key="btn_substitution"
    ):

        hasil = substitution.cari_substitusi(
            bahan_pilihan
        )

        if hasil:

            st.success(
                f"Alternatif untuk {bahan_pilihan}:"
            )

            for nomor, item in enumerate(
                hasil,
                start=1
            ):

                with st.container(border=True):

                    st.subheader(
                        f"{nomor}. {item['bahan']}"
                    )

                    st.write(
                        "**Takaran:**",
                        item["takaran"]
                    )

                    st.write(
                        "**Catatan:**",
                        item["catatan"]
                    )

        else:
            st.warning(
                "Alternatif bahan belum tersedia."
            )


# ==========================================
# FITUR 4: PENGATUR PORSI
# ==========================================

with tab4:

    st.header("🍽️ Pengatur Porsi")

    st.write(
        "Sesuaikan jumlah bahan berdasarkan "
        "jumlah porsi yang diinginkan."
    )

    if "portion_results" not in st.session_state:
        st.session_state.portion_results = []

    keyword_porsi = st.text_input(
        "Masukkan nama resep:",
        placeholder="Contoh: Sup Ayam Telur Kocok",
        key="portion_search_input"
    )

    if st.button(
        "Cari Resep",
        key="btn_portion_search"
    ):

        if keyword_porsi.strip():

            hasil_porsi = portion.cari_resep(
                keyword_porsi
            )

            hasil_porsi = [
                resep for resep in hasil_porsi
                if resep_boleh_tampil(resep)
            ]

            st.session_state.portion_results = hasil_porsi

            if not hasil_porsi:
                st.warning("Resep tidak ditemukan.")

        else:
            st.warning(
                "Masukkan nama resep terlebih dahulu."
            )

    hasil_porsi = st.session_state.portion_results

    if hasil_porsi:

        st.success(
            "Resep berhasil ditemukan."
        )

        pilihan_porsi = st.selectbox(
            "Pilih resep:",
            range(len(hasil_porsi)),
            format_func=lambda i: bersihkan_judul(
                hasil_porsi[i][1]
            ),
            key="portion_recipe_choice"
        )

        resep_porsi = hasil_porsi[pilihan_porsi]

        judul_porsi = bersihkan_judul(
            resep_porsi[1]
        )

        tampilkan_foto(
            judul_porsi,
            width=400
        )

        kolom1, kolom2 = st.columns(2)

        with kolom1:

            porsi_asli = st.number_input(
                "Jumlah porsi asli:",
                min_value=0.1,
                value=2.0,
                step=1.0,
                key="portion_original"
            )

        with kolom2:

            porsi_baru = st.number_input(
                "Jumlah porsi yang diinginkan:",
                min_value=0.1,
                value=4.0,
                step=1.0,
                key="portion_new"
            )

        if st.button(
            "Hitung Takaran Bahan",
            key="btn_calculate_portion"
        ):

            hasil_bahan = portion.hitung_porsi(
                resep_porsi[2],
                porsi_asli,
                porsi_baru
            )

            st.success(
                "Perhitungan takaran berhasil!"
            )

            st.write(
                "**Nama resep:**",
                judul_porsi
            )

            st.write(
                "**Porsi asli:**",
                porsi_asli
            )

            st.write(
                "**Porsi baru:**",
                porsi_baru
            )

            st.write(
                "**Takaran bahan setelah disesuaikan:**"
            )

            st.text(hasil_bahan)

            st.caption(
                "Bahan tanpa takaran angka tetap "
                "mengikuti keterangan resep asli."
            )


# ==========================================
# FITUR 5: VARIASI RESEP
# ==========================================

with tab5:

    st.header("✨ Variasi Resep")

    st.write(
        "Temukan resep lain berdasarkan "
        "kemiripan bahan dan nama masakan."
    )

    if "variation_results" not in st.session_state:
        st.session_state.variation_results = []

    keyword_variation = st.text_input(
        "Masukkan nama resep:",
        placeholder="Contoh: opor ayam",
        key="variation_search_input"
    )

    if st.button(
        "Cari Resep",
        key="btn_variation_search"
    ):

        if keyword_variation.strip():

            hasil_variation = variation.cari_resep(
                keyword_variation
            )

            hasil_variation = [
                resep for resep in hasil_variation
                if resep_boleh_tampil(resep)
            ]

            st.session_state.variation_results = (
                hasil_variation
            )

            if not hasil_variation:
                st.warning("Resep tidak ditemukan.")

        else:
            st.warning(
                "Masukkan nama resep terlebih dahulu."
            )

    hasil_variation = st.session_state.variation_results

    if hasil_variation:

        pilihan_variation = st.selectbox(
            "Pilih resep:",
            range(len(hasil_variation)),
            format_func=lambda i: bersihkan_judul(
                hasil_variation[i][1]
            ),
            key="variation_recipe_choice"
        )

        resep_dipilih = hasil_variation[
            pilihan_variation
        ]

        judul_variation = bersihkan_judul(
            resep_dipilih[1]
        )

        tampilkan_foto(
            judul_variation,
            width=400
        )

        if st.button(
            "Temukan Variasi Resep",
            key="btn_variation"
        ):

            rekomendasi = variation.cari_rekomendasi(
                resep_dipilih[0]
            )

            rekomendasi = [
                item for item in rekomendasi
                if resep_boleh_tampil(item["data"])
            ]

            if rekomendasi:

                st.success(
                    f"Variasi resep untuk {judul_variation}"
                )

                for nomor, item in enumerate(
                    rekomendasi,
                    start=1
                ):

                    resep = item["data"]

                    judul = bersihkan_judul(resep[1])

                    with st.container(border=True):

                        st.subheader(
                            f"{nomor}. {judul}"
                        )

                        tampilkan_foto(judul)

                        st.write(
                            "**Kategori:**",
                            resep[4]
                        )

                        st.write(
                            "**Skor kemiripan:**",
                            item["skor"]
                        )

                        st.write(
                            "**Bahan yang mirip:**",
                            ", ".join(item["bahan_cocok"])
                        )

            else:
                st.warning(
                    "Belum ditemukan variasi resep yang sesuai."
                )


# ==========================================
# FITUR 6: JELAJAH KULINER NUSANTARA
# ==========================================

with tab6:

    st.header("🗺️ Jelajah Kuliner Nusantara")

    st.write(
        "Jelajahi makanan khas dari 38 provinsi "
        "di seluruh Indonesia."
    )

    jumlah_provinsi = sum(
        len(provinsi)
        for provinsi in culinary.WILAYAH_PROVINSI.values()
    )

    st.metric(
        "Jumlah provinsi yang dapat dijelajahi",
        jumlah_provinsi
    )

    daftar_wilayah = list(
        culinary.WILAYAH_PROVINSI.keys()
    )

    wilayah_pilihan = st.selectbox(
        "Pilih wilayah kepulauan:",
        daftar_wilayah,
        key="culinary_region"
    )

    daftar_provinsi = culinary.WILAYAH_PROVINSI[
        wilayah_pilihan
    ]

    provinsi_pilihan = st.selectbox(
        "Pilih provinsi:",
        daftar_provinsi,
        key="culinary_province"
    )

    if st.button(
        "Jelajahi Makanan Khas",
        key="btn_culinary"
    ):

        st.divider()

        st.subheader(
            f"🍲 Kuliner Khas {provinsi_pilihan}"
        )

        daftar_makanan = culinary.kuliner_daerah[
            provinsi_pilihan
        ]

        st.write(
            f"Terdapat {len(daftar_makanan)} referensi "
            f"makanan khas {provinsi_pilihan}."
        )

        for indeks in range(
            0,
            len(daftar_makanan),
            2
        ):

            kolom = st.columns(2)

            for posisi, makanan in enumerate(
                daftar_makanan[indeks:indeks + 2]
            ):

                with kolom[posisi]:

                    nama_makanan = makanan["nama"]

                    with st.container(border=True):

                        st.subheader(
                            f"🍽️ {nama_makanan}"
                        )

                        with st.spinner(
                            f"Mencari foto {nama_makanan}..."
                        ):

                            tampilkan_foto(
                                nama_makanan,
                                konteks=provinsi_pilihan
                            )

                        st.caption(
                            f"Kuliner khas {provinsi_pilihan}"
                        )

                        hasil = culinary.cari_resep_daerah(
                            makanan["keyword"]
                        )

                        hasil = [
                            resep for resep in hasil
                            if resep_boleh_tampil(resep)
                        ]

                        if hasil:

                            st.success(
                                f"Ditemukan {len(hasil)} resep "
                                "di database RasaNusa AI."
                            )

                            with st.expander(
                                "Lihat resep dan cara memasak"
                            ):

                                for nomor, resep in enumerate(
                                    hasil,
                                    start=1
                                ):

                                    judul = bersihkan_judul(
                                        resep[1]
                                    )

                                    st.markdown(
                                        f"**{nomor}. {judul}**"
                                    )

                                    st.write(
                                        "**Kategori:**",
                                        resep[4]
                                    )

                                    st.write("**Bahan-bahan:**")
                                    st.text(resep[2])

                                    st.write(
                                        "**Langkah memasak:**"
                                    )

                                    st.write(resep[3])

                                    if nomor < len(hasil):
                                        st.divider()

                        else:

                            st.info(
                                "Resep belum tersedia di database. "
                                "Makanan ini tetap ditampilkan "
                                "sebagai referensi kuliner daerah."
                            )


# ==========================================
# 13. FOOTER
# ==========================================

st.divider()

st.caption(
    "RasaNusa AI | Asisten Resep Nusantara Berbasis AI"
)

st.caption(
    "Proyek 3AIDA2 | "
    "Aulia Neysyabilla & Raysa Sari Dewi"
)

st.caption(
    "Foto bersumber dari Openverse dan Wikimedia Commons. "
    "Informasi pencipta dan lisensi ditampilkan pada tiap foto."
)