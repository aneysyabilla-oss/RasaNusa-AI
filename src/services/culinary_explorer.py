
import sqlite3
import os

# ==========================================
# LOKASI DATABASE
# ==========================================

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(
        os.path.dirname(os.path.abspath(__file__))
    )
)

db_path = os.path.join(
    PROJECT_ROOT,
    "database",
    "rasanusa.db"
)


# ==========================================
# 7 WILAYAH DAN 38 PROVINSI INDONESIA
# ==========================================

WILAYAH_PROVINSI = {
    "Sumatera": [
        "Aceh",
        "Sumatera Utara",
        "Sumatera Barat",
        "Riau",
        "Jambi",
        "Sumatera Selatan",
        "Bengkulu",
        "Lampung",
        "Kepulauan Bangka Belitung",
        "Kepulauan Riau"
    ],

    "Jawa": [
        "Banten",
        "DKI Jakarta",
        "Jawa Barat",
        "Jawa Tengah",
        "Daerah Istimewa Yogyakarta",
        "Jawa Timur"
    ],

    "Bali dan Nusa Tenggara": [
        "Bali",
        "Nusa Tenggara Barat",
        "Nusa Tenggara Timur"
    ],

    "Kalimantan": [
        "Kalimantan Barat",
        "Kalimantan Tengah",
        "Kalimantan Selatan",
        "Kalimantan Timur",
        "Kalimantan Utara"
    ],

    "Sulawesi": [
        "Sulawesi Utara",
        "Sulawesi Tengah",
        "Sulawesi Selatan",
        "Sulawesi Tenggara",
        "Sulawesi Barat",
        "Gorontalo"
    ],

    "Maluku": [
        "Maluku",
        "Maluku Utara"
    ],

    "Papua": [
        "Papua",
        "Papua Barat",
        "Papua Barat Daya",
        "Papua Tengah",
        "Papua Pegunungan",
        "Papua Selatan"
    ]
}


# ==========================================
# REFERENSI MAKANAN KHAS DAERAH
# ==========================================

DATA_KULINER = {
    "Aceh": [
        ("Mie Aceh", ["mie aceh"]),
        ("Kuah Pliek U", ["kuah pliek"]),
        ("Ayam Tangkap", ["ayam tangkap"])
    ],

    "Sumatera Utara": [
        ("Mie Gomak", ["mie gomak", "mi gomak"]),
        ("Arsik", ["arsik"]),
        ("Bika Ambon", ["bika ambon"])
    ],

    "Sumatera Barat": [
        ("Rendang", ["rendang"]),
        ("Sate Padang", ["sate padang"]),
        ("Dendeng Balado", ["dendeng balado"])
    ],

    "Riau": [
        ("Gulai Ikan Patin", ["gulai ikan patin"]),
        ("Mie Sagu", ["mie sagu", "mi sagu"]),
        ("Asam Pedas Baung", ["asam pedas baung"])
    ],

    "Jambi": [
        ("Gulai Tepek Ikan", ["gulai tepek ikan"]),
        ("Tempoyak Ikan Patin", ["tempoyak ikan patin"]),
        ("Nasi Gemuk", ["nasi gemuk"])
    ],

    "Sumatera Selatan": [
        ("Pempek", ["pempek"]),
        ("Tekwan", ["tekwan"]),
        ("Model", ["model ikan"])
    ],

    "Bengkulu": [
        ("Pendap", ["pendap"]),
        ("Bagar Hiu", ["bagar hiu"]),
        ("Lema", ["lema"])
    ],

    "Lampung": [
        ("Seruit", ["seruit"]),
        ("Gulai Taboh", ["gulai taboh"]),
        ("Geguduh", ["geguduh"])
    ],

    "Kepulauan Bangka Belitung": [
        ("Lempah Kuning", ["lempah kuning"]),
        ("Mie Belitung", ["mie belitung", "mi belitung"]),
        ("Rusip", ["rusip"])
    ],

    "Kepulauan Riau": [
        ("Gonggong", ["gonggong"]),
        ("Mie Tarempa", ["mie tarempa", "mi tarempa"]),
        ("Luti Gendang", ["luti gendang"])
    ],

    "Banten": [
        ("Sate Bandeng", ["sate bandeng"]),
        ("Rabeg", ["rabeg"]),
        ("Angeun Lada", ["angeun lada"])
    ],

    "DKI Jakarta": [
        ("Kerak Telor", ["kerak telor"]),
        ("Soto Betawi", ["soto betawi"]),
        ("Asinan Betawi", ["asinan betawi"])
    ],

    "Jawa Barat": [
        ("Batagor", ["batagor"]),
        ("Karedok", ["karedok"]),
        ("Nasi Timbel", ["nasi timbel"]),
        ("Sate Maranggi", ["sate maranggi"])
    ],

    "Jawa Tengah": [
        ("Lumpia Semarang", ["lumpia semarang"]),
        ("Soto Kudus", ["soto kudus"]),
        ("Garang Asem", ["garang asem"]),
        ("Nasi Liwet", ["nasi liwet"])
    ],

    "Daerah Istimewa Yogyakarta": [
        ("Gudeg", ["gudeg"]),
        ("Sate Klathak", ["sate klathak"]),
        ("Brongkos", ["brongkos"])
    ],

    "Jawa Timur": [
        ("Rawon", ["rawon"]),
        ("Rujak Cingur", ["rujak cingur"]),
        ("Soto Lamongan", ["soto lamongan"]),
        ("Pecel Madiun", ["pecel madiun"])
    ],

    "Bali": [
        ("Ayam Betutu", ["ayam betutu"]),
        ("Sate Lilit", ["sate lilit"]),
        ("Lawar", ["lawar"]),
        ("Nasi Jinggo", ["nasi jinggo"])
    ],

    "Nusa Tenggara Barat": [
        ("Ayam Taliwang", ["ayam taliwang"]),
        ("Plecing Kangkung", ["plecing kangkung"]),
        ("Sate Rembiga", ["sate rembiga"])
    ],

    "Nusa Tenggara Timur": [
        ("Se'i", ["sei", "se'i"]),
        ("Jagung Bose", ["jagung bose"]),
        ("Catemak Jagung", ["catemak jagung"])
    ],

    "Kalimantan Barat": [
        ("Bubur Pedas", ["bubur pedas"]),
        ("Chai Kue", ["chai kue"]),
        ("Pengkang", ["pengkang"])
    ],

    "Kalimantan Tengah": [
        ("Juhu Singkah", ["juhu singkah"]),
        ("Kalumpe", ["kalumpe"]),
        ("Wadi", ["wadi"])
    ],

    "Kalimantan Selatan": [
        ("Soto Banjar", ["soto banjar"]),
        ("Ketupat Kandangan", ["ketupat kandangan"]),
        ("Bingka", ["bingka"])
    ],

    "Kalimantan Timur": [
        ("Nasi Bekepor", ["nasi bekepor"]),
        ("Ayam Cincane", ["ayam cincane"]),
        ("Amplang", ["amplang"])
    ],

    "Kalimantan Utara": [
        ("Kepiting Soka", ["kepiting soka"]),
        ("Tudai", ["tudai"]),
        ("Nasi Subut", ["nasi subut"])
    ],

    "Sulawesi Utara": [
        ("Tinutuan", ["tinutuan"]),
        ("Cakalang Fufu", ["cakalang fufu"]),
        ("Ayam Rica-Rica", ["ayam rica rica", "ayam rica-rica"])
    ],

    "Sulawesi Tengah": [
        ("Kaledo", ["kaledo"]),
        ("Uta Dada", ["uta dada"]),
        ("Palumara", ["palumara"])
    ],

    "Sulawesi Selatan": [
        ("Coto Makassar", ["coto makassar"]),
        ("Pallubasa", ["pallubasa"]),
        ("Sup Konro", ["sup konro", "sop konro"]),
        ("Kapurung", ["kapurung"])
    ],

    "Sulawesi Tenggara": [
        ("Sinonggi", ["sinonggi"]),
        ("Kasoami", ["kasoami"]),
        ("Lapa-Lapa", ["lapa lapa", "lapa-lapa"])
    ],

    "Sulawesi Barat": [
        ("Jepa", ["jepa"]),
        ("Bau Peapi", ["bau peapi"]),
        ("Tetu", ["tetu"])
    ],

    "Gorontalo": [
        ("Binte Biluhuta", ["binte biluhuta"]),
        ("Ilabulo", ["ilabulo"]),
        ("Sate Tuna", ["sate tuna"])
    ],

    "Maluku": [
        ("Papeda", ["papeda"]),
        ("Ikan Kuah Pala Banda", ["ikan kuah pala banda"]),
        ("Kohu-Kohu", ["kohu kohu", "kohu-kohu"])
    ],

    "Maluku Utara": [
        ("Gohu Ikan", ["gohu ikan"]),
        ("Papeda", ["papeda"]),
        ("Sagu Lempeng", ["sagu lempeng"])
    ],

    "Papua": [
        ("Papeda", ["papeda"]),
        ("Ikan Bakar Manokwari", ["ikan bakar manokwari"]),
        ("Sate Ulat Sagu", ["sate ulat sagu"])
    ],

    "Papua Barat": [
        ("Ikan Bakar Manokwari", ["ikan bakar manokwari"]),
        ("Papeda", ["papeda"]),
        ("Sagu Lempeng", ["sagu lempeng"])
    ],

    "Papua Barat Daya": [
        ("Gani Hu", ["gani hu"]),
        ("Ikan Kuah Kuning", ["ikan kuah kuning"]),
        ("Papeda", ["papeda"])
    ],

    "Papua Tengah": [
        ("Papeda", ["papeda"]),
        ("Tambelo", ["tambelo"]),
        ("Sagu Lempeng", ["sagu lempeng"])
    ],

    "Papua Pegunungan": [
        ("Ubi Jalar", ["ubi jalar"]),
        ("Udang Selingkuh", ["udang selingkuh"]),
        ("Bakar Batu", ["bakar batu"])
    ],

    "Papua Selatan": [
        ("Aunu Senebre", ["aunu senebre"]),
        ("Sagu Sep", ["sagu sep"]),
        ("Sate Ulat Sagu", ["sate ulat sagu"])
    ]
}


# Mengubah data menjadi format yang digunakan aplikasi
kuliner_daerah = {
    provinsi: [
        {
            "nama": nama,
            "keyword": keyword
        }
        for nama, keyword in daftar_makanan
    ]
    for provinsi, daftar_makanan in DATA_KULINER.items()
}


# ==========================================
# FUNGSI PENCARIAN RESEP
# ==========================================

def cari_resep_daerah(keyword):
    # Memeriksa keberadaan database
    if not os.path.exists(db_path):
        return []

    # Mendukung satu keyword atau beberapa keyword
    if isinstance(keyword, str):
        keyword = [keyword]

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    hasil = {}

    try:
        for kata in keyword:
            cursor.execute("""
                SELECT recipe_id, Title, Ingredients, Steps, Category
                FROM recipes
                WHERE LOWER(Title) LIKE ?
                LIMIT 5
            """, (f"%{kata.lower()}%",))

            data = cursor.fetchall()

            for resep in data:
                hasil[resep[0]] = resep

    finally:
        conn.close()

    return list(hasil.values())[:5]


# ==========================================
# FUNGSI MENAMPILKAN KULINER DAERAH
# ==========================================

def tampilkan_kuliner(nama_provinsi):
    if nama_provinsi not in kuliner_daerah:
        print("Provinsi tidak ditemukan.")
        return

    daftar_makanan = kuliner_daerah[nama_provinsi]

    print(
        f"\n===== KULINER KHAS {nama_provinsi.upper()} ====="
    )

    for makanan in daftar_makanan:
        print(f"\nNama makanan: {makanan['nama']}")

        hasil = cari_resep_daerah(
            makanan["keyword"]
        )

        if hasil:
            print("Resep tersedia di database:")

            for nomor, resep in enumerate(hasil, start=1):
                print(f"{nomor}. {resep[1]}")
                print("ID Resep:", resep[0])
                print("Kategori:", resep[4])

        else:
            print(
                "Resep belum tersedia di database RasaNusa AI."
            )

    print("\n===== EKSPLORASI SELESAI =====")


# ==========================================
# PENGUJIAN CULINARY EXPLORER
# ==========================================

if __name__ == "__main__":

    print("===== RASANUSA AI =====")
    print("===== JELAJAH KULINER NUSANTARA =====")

    daftar_wilayah = list(WILAYAH_PROVINSI.keys())

    print("\nPilih wilayah kepulauan:")

    for nomor, wilayah in enumerate(daftar_wilayah, start=1):
        print(f"{nomor}. {wilayah}")

    try:
        pilihan_wilayah = int(
            input("\nMasukkan nomor wilayah: ")
        )

        if pilihan_wilayah < 1 or pilihan_wilayah > len(daftar_wilayah):
            print("Pilihan wilayah tidak valid.")

        else:
            wilayah_dipilih = daftar_wilayah[pilihan_wilayah - 1]

            daftar_provinsi = WILAYAH_PROVINSI[
                wilayah_dipilih
            ]

            print(
                f"\n===== PROVINSI DI WILAYAH {wilayah_dipilih.upper()} ====="
            )

            for nomor, provinsi in enumerate(daftar_provinsi, start=1):
                print(f"{nomor}. {provinsi}")

            pilihan_provinsi = int(
                input("\nPilih nomor provinsi: ")
            )

            if pilihan_provinsi < 1 or pilihan_provinsi > len(daftar_provinsi):
                print("Pilihan provinsi tidak valid.")

            else:
                provinsi_dipilih = daftar_provinsi[
                    pilihan_provinsi - 1
                ]

                tampilkan_kuliner(provinsi_dipilih)

    except ValueError:
        print("Masukkan pilihan berupa angka.")
