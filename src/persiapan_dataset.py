import pandas as pd
import os

# Lokasi dataset hasil preprocessing
file_path = "data/processed/recipes_clean.csv"

# Lokasi penyimpanan dataset yang sudah disiapkan
output_path = "data/processed/recipes_ready.csv"

# Membaca dataset
df = pd.read_csv(file_path)

print("===== PERSIAPAN DATASET RASANUSA AI =====")

# 1. Memilih kolom yang dibutuhkan
kolom_dibutuhkan = [
    "Title",
    "Ingredients",
    "Steps",
    "Category",
    "recipe_text"
]

df_ready = df[kolom_dibutuhkan].copy()

print("\n1. Kolom yang digunakan:")
print(df_ready.columns.tolist())

# 2. Menghapus spasi di awal dan akhir teks
for kolom in kolom_dibutuhkan:
    df_ready[kolom] = df_ready[kolom].astype(str).str.strip()

print("\n2. Format teks berhasil dirapikan.")

# 3. Membuat ID untuk setiap resep
df_ready.insert(
    0,
    "recipe_id",
    range(1, len(df_ready) + 1)
)

print("\n3. ID resep berhasil dibuat.")

# 4. Membuat folder penyimpanan jika belum tersedia
os.makedirs("data/processed", exist_ok=True)

# 5. Menyimpan dataset
df_ready.to_csv(output_path, index=False)

print("\n===== HASIL PERSIAPAN DATASET =====")
print("Jumlah resep:", len(df_ready))
print("Jumlah kolom:", len(df_ready.columns))
print("Kolom:", df_ready.columns.tolist())
print("File tersimpan:", output_path)

print("\n===== PERSIAPAN DATASET SELESAI =====")