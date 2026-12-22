
import sqlite3
import os
import re

# Lokasi database
db_path = "database/rasanusa.db"


def tokenisasi(teks):
    # Mengubah teks menjadi kumpulan kata
    kata = set(
        re.findall(r"[a-zA-Z]+", str(teks).lower())
    )

    # Menyamakan beberapa penulisan kata
    if "telor" in kata:
        kata.remove("telor")
        kata.add("telur")

    # Menghapus kata umum yang tidak membantu pencarian
    kata_umum = {
        "dan", "atau", "dengan", "secukupnya", "sesuai",
        "selera", "buah", "butir", "siung", "batang",
        "lembar", "ruas", "bungkus", "sachet", "sdt",
        "sdm", "gram", "gr", "kg", "ml", "liter",
        "sendok", "makan", "teh", "besar", "kecil",
        "iris", "diiris", "cincang", "halus", "geprek",
        "untuk", "bahan", "tambahkan", "masukkan",
        "aduk", "masak", "resep", "ala", "enak",
        "garam", "gula", "minyak", "air", "bawang",
        "putih", "merah", "lada", "merica",
        "penyedap", "kaldu", "bubuk", "ekor",
        "daun", "secukupnya", "pack", "pcs",
        "kental"
    }

    return kata - kata_umum


def normalisasi_judul(judul):
    # Menyamakan format judul agar duplikat dikenali
    judul = str(judul).lower().replace("telor", "telur")

    kata = re.findall(r"[a-z0-9]+", judul)

    # Menghapus kata penghubung pada judul
    kata = [
        item for item in kata
        if item not in {"dan"}
    ]

    return " ".join(kata)


def cari_resep(keyword):
    # Memeriksa keberadaan database
    if not os.path.exists(db_path):
        print("Database tidak ditemukan.")
        return []

    # Membersihkan input pengguna
    keyword = keyword.strip()

    # Menghubungkan ke database
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Mencari resep berdasarkan nama
    cursor.execute("""
        SELECT recipe_id, Title, Ingredients, Category
        FROM recipes
        WHERE Title LIKE ?
        LIMIT 10
    """, (f"%{keyword}%",))

    hasil = cursor.fetchall()
    conn.close()

    return hasil


def cari_rekomendasi(recipe_id, jumlah=5):
    # Menghubungkan ke database
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Mengambil resep yang dipilih pengguna
    cursor.execute("""
        SELECT recipe_id, Title, Ingredients, Category
        FROM recipes
        WHERE recipe_id = ?
    """, (recipe_id,))

    resep_asli = cursor.fetchone()

    if not resep_asli:
        conn.close()
        return []

    # Mengambil resep lain dengan kategori yang sama
    cursor.execute("""
        SELECT recipe_id, Title, Ingredients, Category
        FROM recipes
        WHERE Category = ? AND recipe_id != ?
    """, (resep_asli[3], recipe_id))

    semua_resep = cursor.fetchall()
    conn.close()

    # Mengambil kata dari judul dan bahan resep asli
    judul_asli = tokenisasi(resep_asli[1])
    bahan_asli = tokenisasi(resep_asli[2])

    # Menghapus nama bahan utama dari kata kunci jenis masakan
    kata_umum_judul = {
        "ayam", "telur", "telor", "tahu", "tempe",
        "daging", "sayur", "ikan", "udang", "bebek",
        "sapi", "kentang", "nasi", "mie", "bakso",
        "sosis", "plus", "with"
    }

    # Mengambil kata utama untuk menentukan jenis resep
    kata_kunci = judul_asli - kata_umum_judul

    hasil = []
    judul_terpakai = set()

    # Menyamakan judul resep asli
    judul_asli_normal = normalisasi_judul(resep_asli[1])

    # Membandingkan resep asli dengan resep lainnya
    for resep in semua_resep:
        judul_normal = normalisasi_judul(resep[1])

        # Menghindari resep yang sama persis
        if judul_normal == judul_asli_normal:
            continue

        # Menghindari judul resep yang duplikat
        if judul_normal in judul_terpakai:
            continue

        judul_rekomendasi = tokenisasi(resep[1])

        # Memprioritaskan resep dengan jenis masakan serupa
        judul_mirip = kata_kunci.intersection(
            judul_rekomendasi
        )

        # Melewati resep yang tidak memiliki jenis masakan serupa
        if kata_kunci and not judul_mirip:
            continue

        bahan_rekomendasi = tokenisasi(resep[2])

        # Menghitung bahan yang sama
        bahan_cocok = bahan_asli.intersection(
            bahan_rekomendasi
        )

        # Menghitung skor kemiripan
        skor = (
            len(bahan_cocok) +
            (3 * len(judul_mirip))
        )

        # Menyimpan hasil rekomendasi
        if skor > 0:
            hasil.append({
                "data": resep,
                "skor": skor,
                "bahan_cocok": sorted(bahan_cocok)
            })

            judul_terpakai.add(judul_normal)

    # Mengurutkan berdasarkan skor kemiripan
    hasil.sort(
        key=lambda x: x["skor"],
        reverse=True
    )

    return hasil[:jumlah]


# Menguji fitur Recipe Variation Explorer
if __name__ == "__main__":
    print("===== RECIPE VARIATION EXPLORER =====")

    keyword = input(
        "\nMasukkan nama resep yang ingin dicari: "
    )

    hasil = cari_resep(keyword)

    if hasil:
        print("\n===== PILIH RESEP =====")

        for nomor, resep in enumerate(hasil, start=1):
            print(f"{nomor}. {resep[1]}")
            print("Kategori:", resep[3])

        try:
            pilihan = int(input("\nPilih nomor resep: "))

            if pilihan < 1 or pilihan > len(hasil):
                print("Pilihan resep tidak valid.")

            else:
                resep_dipilih = hasil[pilihan - 1]

                print(
                    "\nResep yang dipilih:",
                    resep_dipilih[1]
                )

                print("Kategori:", resep_dipilih[3])

                rekomendasi = cari_rekomendasi(
                    resep_dipilih[0]
                )

                print(
                    "\n===== REKOMENDASI VARIASI RESEP ====="
                )

                if rekomendasi:
                    for nomor, item in enumerate(
                        rekomendasi, start=1
                    ):
                        resep = item["data"]

                        print(f"\n{nomor}. {resep[1]}")
                        print("Kategori:", resep[3])
                        print("Skor kemiripan:", item["skor"])

                        print(
                            "Bahan yang mirip:",
                            ", ".join(item["bahan_cocok"])
                        )

                else:
                    print(
                        "Belum ada rekomendasi resep "
                        "yang sesuai."
                    )

        except ValueError:
            print("Masukkan pilihan berupa angka.")

    else:
        print("\nResep tidak ditemukan.")

    print("\n===== PENCARIAN SELESAI =====")
