import sqlite3

# Lokasi database
db_path = "database/rasanusa.db"


def cari_resep(keyword):
    # Menghubungkan ke database
    conn = sqlite3.connect(db_path)

    cursor = conn.cursor()

    # Mencari resep berdasarkan nama atau kategori
    query = """
        SELECT recipe_id, Title, Ingredients, Steps, Category
        FROM recipes
        WHERE Title LIKE ? OR Category LIKE ?
        LIMIT 10
    """

    # Menjalankan pencarian
    kata_kunci = f"%{keyword}%"

    cursor.execute(
        query,
        (kata_kunci, kata_kunci)
    )

    hasil = cursor.fetchall()

    # Menutup koneksi database
    conn.close()

    return hasil


# Menguji fungsi pencarian
if __name__ == "__main__":
    keyword = input("Masukkan nama makanan atau kategori: ")

    hasil = cari_resep(keyword)

    print("\n===== HASIL PENCARIAN RESEP =====")

    if hasil:
        for resep in hasil:
            print("\nID Resep:", resep[0])
            print("Nama:", resep[1])
            print("Bahan:", resep[2])
            print("Langkah:", resep[3])
            print("Kategori:", resep[4])
    else:
        print("Resep tidak ditemukan.")