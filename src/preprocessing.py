
import pandas as pd
import os

# Lokasi dataset asli
file_path = "data/raw/recipes.csv"

# Lokasi penyimpanan dataset hasil preprocessing
output_path = "data/processed/recipes_clean.csv"

# Membaca dataset
df = pd.read_csv(file_path)

print("===== PREPROCESSING DATASET RASANUSA AI =====")

# 1. Menghapus spasi berlebihan pada seluruh kolom teks
kolom_teks = ["Title", "Ingredients", "Steps", "Category", "URL", "recipe_text"]

for kolom in kolom_teks:
    df[kolom] = (
        df[kolom]
        .astype(str)
        .str.strip()
        .str.replace(r"[ \t]+", " ", regex=True)
    )

print("\n1. Spasi berlebihan berhasil dirapikan.")

# 2. Menghapus baris yang memiliki informasi penting kosong
df = df.dropna(subset=["Title", "Ingredients", "Steps", "recipe_text"])

print("2. Data dengan informasi penting kosong diperiksa.")

# 3. Menghapus baris duplikat yang identik pada seluruh kolom
jumlah_awal = len(df)

df = df.drop_duplicates()

jumlah_duplikat = jumlah_awal - len(df)

print("3. Jumlah baris duplikat identik yang dihapus:", jumlah_duplikat)

# 4. Mengatur ulang nomor indeks
df = df.reset_index(drop=True)

# 5. Membuat folder processed jika belum tersedia
os.makedirs("data/processed", exist_ok=True)

# 6. Menyimpan dataset hasil preprocessing
df.to_csv(output_path, index=False)

print("\n===== HASIL PREPROCESSING =====")
print("Jumlah data sebelum preprocessing:", jumlah_awal)
print("Jumlah data setelah preprocessing:", len(df))
print("Jumlah kolom:", len(df.columns))
print("Lokasi file hasil:", output_path)

print("\n===== PREPROCESSING SELESAI =====")
