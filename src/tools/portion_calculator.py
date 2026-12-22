
import sqlite3
import re
import os

# Lokasi database
db_path = "database/rasanusa.db"


def cari_resep(keyword):
    # Membersihkan input pengguna
    keyword = keyword.strip()

    # Memeriksa database
    if not os.path.exists(db_path):
        print("Database tidak ditemukan.")
        return []

    # Menghubungkan ke database
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Mencari resep berdasarkan nama
    cursor.execute("""
        SELECT recipe_id, Title, Ingredients
        FROM recipes
        WHERE Title LIKE ?
        LIMIT 10
    """, (f"%{keyword}%",))

    hasil = cursor.fetchall()

    # Menutup koneksi database
    conn.close()

    return hasil


def ubah_ke_angka(teks):
    # Mengubah pecahan atau angka menjadi nilai numerik
    teks = teks.strip().replace(",", ".")

    if " " in teks:
        bagian = teks.split()
        angka_bulat = float(bagian[0])
        pecahan = bagian[1].split("/")

        return angka_bulat + (
            float(pecahan[0]) / float(pecahan[1])
        )

    if "/" in teks:
        pembilang, penyebut = teks.split("/")
        return float(pembilang) / float(penyebut)

    return float(teks)


def format_angka(angka):
    # Menghilangkan angka desimal yang tidak diperlukan
    if angka.is_integer():
        return str(int(angka))

    return f"{angka:.2f}".rstrip("0").rstrip(".")


def hitung_porsi(ingredients, porsi_asli, porsi_baru):
    # Menghitung faktor pengali porsi
    faktor = porsi_baru / porsi_asli

    # Pola untuk membaca angka di awal baris bahan
    pola_angka = (
        r"^(?P<prefix>\s*(?:[-*•]\s*)?)"
        r"(?P<angka1>\d+\s+\d+/\d+|\d+/\d+|\d+(?:[.,]\d+)?)"
        r"(?:\s*-\s*(?P<angka2>\d+\s+\d+/\d+|\d+/\d+|\d+(?:[.,]\d+)?))?"
        r"(?P<sisa>.*)$"
    )

    hasil = []

    # Menghitung ulang setiap baris bahan
    for baris in ingredients.splitlines():
        cocok = re.match(pola_angka, baris.strip())

        if cocok:
            prefix = cocok.group("prefix")
            angka1 = ubah_ke_angka(cocok.group("angka1"))
            angka2 = cocok.group("angka2")
            sisa = cocok.group("sisa")

            angka_baru = angka1 * faktor

            if angka2:
                angka_akhir = ubah_ke_angka(angka2)
                angka_akhir_baru = angka_akhir * faktor

                jumlah_baru = (
                    format_angka(angka_baru)
                    + "-"
                    + format_angka(angka_akhir_baru)
                )
            else:
                jumlah_baru = format_angka(angka_baru)

            baris_baru = prefix + jumlah_baru + sisa
            hasil.append(baris_baru)

        else:
            hasil.append(baris)

    return "\n".join(hasil)


# Menguji fitur Portion Calculator
if __name__ == "__main__":
    print("===== PORTION CALCULATOR =====")

    keyword = input("\nMasukkan nama resep: ")

    hasil = cari_resep(keyword)

    if not hasil:
        print("\nResep tidak ditemukan.")

    else:
        print("\n===== HASIL PENCARIAN RESEP =====")

        for nomor, resep in enumerate(hasil, start=1):
            print(f"{nomor}. {resep[1]}")

        try:
            pilihan = int(input("\nPilih nomor resep: "))

            if pilihan < 1 or pilihan > len(hasil):
                print("Pilihan resep tidak valid.")

            else:
                resep = hasil[pilihan - 1]

                print("\nNama resep:", resep[1])

                porsi_asli = float(input("\nPorsi asli: "))
                porsi_baru = float(input("Porsi baru: "))

                if porsi_asli <= 0 or porsi_baru <= 0:
                    print("\nJumlah porsi harus lebih dari nol.")

                else:
                    bahan_baru = hitung_porsi(
                        resep[2],
                        porsi_asli,
                        porsi_baru
                    )

                    print("\n===== HASIL PERHITUNGAN PORSI =====")
                    print("Nama resep:", resep[1])
                    print("Porsi asli:", porsi_asli)
                    print("Porsi baru:", porsi_baru)

                    print("\nJumlah bahan setelah disesuaikan:")
                    print(bahan_baru)

                    print("\n===== PERHITUNGAN SELESAI =====")

        except ValueError:
            print("\nInput harus berupa angka.")
