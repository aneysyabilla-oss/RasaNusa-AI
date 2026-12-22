
import pandas as pd

# Lokasi dataset
file_path = "data/raw/recipes.csv"

# Membaca dataset
df = pd.read_csv(file_path)

# Menampilkan informasi dasar dataset
print("===== INFORMASI DATASET RASANUSA AI =====")

print("\n1. Lima data pertama:")
print(df.head())

print("\n2. Ukuran dataset:")
print("Jumlah baris dan kolom:", df.shape)

print("\n3. Nama kolom:")
print(df.columns.tolist())

print("\n4. Informasi tipe data:")
df.info()

print("\n5. Jumlah data kosong:")
print(df.isnull().sum())

print("\n6. Jumlah data duplikat:")
print(df.duplicated().sum())

print("\n===== PEMERIKSAAN SELESAI =====")