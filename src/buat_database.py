import pandas as pd
import sqlite3
import os

# Lokasi dataset yang sudah disiapkan
csv_path = "data/processed/recipes_ready.csv"

# Lokasi database
db_path = "database/rasanusa.db"

print("===== PEMBUATAN DATABASE RASANUSA AI =====")

# 1. Membaca dataset resep
df = pd.read_csv(csv_path)

print("\n1. Dataset berhasil dibaca.")
print("Jumlah resep:", len(df))

# 2. Membuat folder database jika belum tersedia
os.makedirs("database", exist_ok=True)

# 3. Menghubungkan ke database SQLite
conn = sqlite3.connect(db_path)

# 4. Memasukkan data resep ke tabel recipes
df.to_sql(
    "recipes",
    conn,
    if_exists="replace",
    index=False
)

print("\n2. Data resep berhasil dimasukkan ke database.")

# 5. Memeriksa jumlah data dalam database
cursor = conn.cursor()

cursor.execute("SELECT COUNT(*) FROM recipes")
jumlah_resep = cursor.fetchone()[0]

# 6. Menampilkan contoh resep
cursor.execute("""
    SELECT recipe_id, Title, Category
    FROM recipes
    LIMIT 5
""")

contoh_resep = cursor.fetchall()

print("\n3. Jumlah resep dalam database:")
print(jumlah_resep)

print("\n4. Contoh resep dalam database:")

for resep in contoh_resep:
    print(resep)

# 7. Menutup koneksi database
conn.close()

print("\nLokasi database:", db_path)
print("\n===== PEMBUATAN DATABASE SELESAI =====")