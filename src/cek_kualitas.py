import pandas as pd

# Membaca dataset
file_path = "data/raw/recipes.csv"
df = pd.read_csv(file_path)

print("===== PEMERIKSAAN DUPLIKASI RESEP =====")

# Membuat kolom sementara untuk pemeriksaan judul
df["judul_bersih"] = df["Title"].str.lower().str.strip()

# Mengambil semua judul yang terdeteksi sama
duplikat = df[df["judul_bersih"].duplicated(keep=False)]

# Mengurutkan berdasarkan judul
duplikat = duplikat.sort_values("judul_bersih")

print("\n1. Jumlah baris dengan judul yang sama:")
print(len(duplikat))

print("\n2. Contoh judul yang sama:")
print(duplikat[["Title", "Ingredients", "Steps"]].head(10))

print("\n===== PEMERIKSAAN SELESAI =====")