
import sqlite3
import os
import re

# Lokasi database
db_path = "database/rasanusa.db"


def cocok_bahan(bahan_dicari, teks_bahan):
    # Mengubah teks menjadi huruf kecil
    bahan = bahan_dicari.strip().lower()
    teks = str(teks_bahan).lower()

    # Menghilangkan penyebutan ayam yang bukan daging ayam
    if bahan == "ayam":
        frasa_bukan_daging = [
            r"\btelur\s+ayam\b",
            r"\bkaldu\s+ayam\b",
            r"\bmasako(?:\s+rasa)?\s+ayam\b",
            r"\broyco(?:\s+rasa)?\s+ayam\b",
            r"\bpenyedap(?:\s+rasa)?\s+ayam\b",
            r"\brasa\s+ayam\b"
        ]

        for pola in frasa_bukan_daging:
            teks = re.sub(pola, " ", teks)

    # Memeriksa kecocokan kata secara utuh
    pola = rf"(?<!\w){re.escape(bahan)}(?!\w)"

    return re.search(pola, teks) is not None


def cari_resep_berdasarkan_bahan(daftar_bahan):
    # Memeriksa keberadaan database
    if not os.path.exists(db_path):
        print("Database tidak ditemukan.")
        return []

    # Membersihkan input bahan
    bahan_dicari = list(dict.fromkeys(
        bahan.strip().lower()
        for bahan in daftar_bahan
        if bahan.strip()
    ))

    if not bahan_dicari:
        print("Masukkan minimal satu bahan.")
        return []

    # Menghubungkan ke database
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Mengambil seluruh resep
    cursor.execute("""
        SELECT recipe_id, Title, Ingredients, Steps, Category
        FROM recipes
    """)

    semua_resep = cursor.fetchall()

    # Menutup koneksi database
    conn.close()

    hasil = []

    # Memeriksa kecocokan bahan pada setiap resep
    for resep in semua_resep:
        bahan_resep = resep[2]
        bahan_cocok = []

        for bahan in bahan_dicari:
            if cocok_bahan(bahan, bahan_resep):
                bahan_cocok.append(bahan)

        # Menyimpan resep yang memiliki bahan cocok
        if bahan_cocok:
            hasil.append({
                "data": resep,
                "jumlah_cocok": len(bahan_cocok),
                "bahan_cocok": bahan_cocok
            })

    # Mengurutkan resep berdasarkan jumlah bahan yang cocok
    hasil.sort(
        key=lambda x: x["jumlah_cocok"],
        reverse=True
    )

    return hasil[:10]


# Menguji fitur Smart Ingredient Matcher
if __name__ == "__main__":
    print("===== SMART INGREDIENT MATCHER =====")

    input_bahan = input(
        "\nMasukkan bahan yang tersedia (pisahkan dengan koma): "
    )

    daftar_bahan = input_bahan.split(",")

    hasil = cari_resep_berdasarkan_bahan(daftar_bahan)

    print("\n===== HASIL PENCARIAN RESEP =====")

    if hasil:
        for nomor, item in enumerate(hasil, start=1):
            resep = item["data"]

            print(f"\n{nomor}. {resep[1]}")
            print("ID Resep:", resep[0])
            print("Kategori:", resep[4])
            print("Jumlah bahan cocok:", item["jumlah_cocok"])
            print("Bahan yang cocok:", ", ".join(item["bahan_cocok"]))
            print("Bahan lengkap:", resep[2])
            print("Langkah memasak:", resep[3])
    else:
        print("Tidak ditemukan resep yang cocok.")

    print("\n===== PENCARIAN SELESAI =====")
