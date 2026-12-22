
# Dictionary alternatif bahan masakan
substitusi_bahan = {
    "santan": [
        {
            "bahan": "Susu evaporasi",
            "takaran": "1:1",
            "catatan": "Cocok untuk masakan berkuah, tetapi rasa gurihnya berbeda."
        },
        {
            "bahan": "Susu kedelai tanpa gula",
            "takaran": "1:1",
            "catatan": "Memberikan rasa yang lebih ringan."
        },
        {
            "bahan": "Kemiri yang dihaluskan dan dicampur air",
            "takaran": "Sesuaikan kekentalan",
            "catatan": "Memberikan tekstur kental dan rasa gurih."
        }
    ],

    "telur": [
        {
            "bahan": "Tahu yang dihancurkan",
            "takaran": "Sesuai kebutuhan resep",
            "catatan": "Cocok untuk beberapa tumisan dan isian."
        },
        {
            "bahan": "Pisang yang dihaluskan",
            "takaran": "1/2 buah untuk 1 telur",
            "catatan": "Cocok untuk adonan kue manis."
        }
    ],

    "tepung terigu": [
        {
            "bahan": "Tepung beras",
            "takaran": "1:1 sebagai percobaan awal",
            "catatan": "Cocok untuk beberapa jenis gorengan."
        },
        {
            "bahan": "Tepung tapioka",
            "takaran": "Sesuai kebutuhan resep",
            "catatan": "Memberikan tekstur lebih kenyal."
        }
    ],

    "tepung maizena": [
        {
            "bahan": "Tepung tapioka",
            "takaran": "1:1",
            "catatan": "Dapat digunakan untuk mengentalkan kuah."
        },
        {
            "bahan": "Tepung kentang",
            "takaran": "1:1 sebagai percobaan awal",
            "catatan": "Dapat digunakan sebagai pengental."
        }
    ],

    "mentega": [
        {
            "bahan": "Margarin",
            "takaran": "1:1",
            "catatan": "Cocok untuk menumis dan beberapa adonan."
        },
        {
            "bahan": "Minyak goreng",
            "takaran": "Sekitar 3/4 takaran mentega",
            "catatan": "Cocok untuk memasak, tetapi teksturnya berbeda."
        }
    ],

    "margarin": [
        {
            "bahan": "Mentega",
            "takaran": "1:1",
            "catatan": "Dapat digunakan untuk menumis dan membuat adonan."
        },
        {
            "bahan": "Minyak goreng",
            "takaran": "Sekitar 3/4 takaran margarin",
            "catatan": "Aroma dan hasil akhirnya dapat berbeda."
        }
    ],

    "kecap manis": [
        {
            "bahan": "Kecap asin dan gula merah",
            "takaran": "Campurkan sedikit demi sedikit",
            "catatan": "Memberikan rasa manis dan asin, tetapi warna berbeda."
        }
    ],

    "gula merah": [
        {
            "bahan": "Gula aren",
            "takaran": "1:1",
            "catatan": "Memiliki karakter rasa yang mirip."
        },
        {
            "bahan": "Gula pasir",
            "takaran": "Sesuaikan tingkat kemanisan",
            "catatan": "Menggantikan rasa manis, tetapi aromanya berbeda."
        }
    ],

    "kaldu bubuk": [
        {
            "bahan": "Garam dan bawang putih",
            "takaran": "Sesuaikan dengan selera",
            "catatan": "Memberikan rasa gurih sederhana."
        },
        {
            "bahan": "Kaldu ayam atau kaldu sayuran buatan sendiri",
            "takaran": "Sesuaikan dengan cairan resep",
            "catatan": "Memberikan rasa gurih alami."
        }
    ],

    "jeruk nipis": [
        {
            "bahan": "Jeruk lemon",
            "takaran": "1:1",
            "catatan": "Memberikan rasa asam dengan aroma berbeda."
        },
        {
            "bahan": "Cuka makan",
            "takaran": "Gunakan sedikit demi sedikit",
            "catatan": "Memberikan rasa asam, tetapi aromanya berbeda."
        }
    ]
}


def cari_substitusi(nama_bahan):
    # Membersihkan input pengguna
    bahan = nama_bahan.strip().lower()

    # Mencari alternatif bahan
    hasil = substitusi_bahan.get(bahan)

    return hasil


# Menguji fitur Ingredient Substitution
if __name__ == "__main__":
    print("===== INGREDIENT SUBSTITUTION =====")

    bahan_dicari = input(
        "\nMasukkan nama bahan yang ingin diganti: "
    )

    hasil = cari_substitusi(bahan_dicari)

    print("\n===== HASIL ALTERNATIF BAHAN =====")

    if hasil:
        print("\nAlternatif untuk", bahan_dicari, ":")

        for nomor, item in enumerate(hasil, start=1):
            print("\n", nomor, ".", item["bahan"])
            print("Takaran:", item["takaran"])
            print("Catatan:", item["catatan"])

    else:
        print(
            "\nMaaf, alternatif untuk",
            bahan_dicari,
            "belum tersedia."
        )

    print("\n===== PENCARIAN SELESAI =====")
