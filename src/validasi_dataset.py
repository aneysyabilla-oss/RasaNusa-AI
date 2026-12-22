import pandas as pd

# Lokasi dataset hasil preprocessing
file_path = "data/processed/recipes_clean.csv"

# Membaca dataset
df = pd.read_csv(file_path)

print("===== VALIDASI DATASET HASIL PREPROCESSING =====")

# 1. Memeriksa ukuran dataset
print("\n1. Ukuran dataset:")
print("Jumlah baris:", len(df))
print("Jumlah kolom:", len(df.columns))

# 2. Memeriksa data kosong
print("\n2. Jumlah data kosong:")
print(df.isnull().sum())

# 3. Memeriksa duplikasi data
print("\n3. Jumlah baris duplikat:")
print(df.duplicated().sum())

# 4. Memeriksa apakah ada bahan yang kosong
print("\n4. Jumlah resep tanpa bahan:")
print(df["Ingredients"].astype(str).str.strip().eq("").sum())

# 5. Memeriksa apakah ada langkah memasak yang kosong
print("\n5. Jumlah resep tanpa langkah memasak:")
print(df["Steps"].astype(str).str.strip().eq("").sum())

# 6. Menampilkan contoh resep
print("\n6. Contoh data hasil preprocessing:")
print(df[["Title", "Ingredients", "Steps"]].head(3))

print("\n===== VALIDASI SELESAI =====")