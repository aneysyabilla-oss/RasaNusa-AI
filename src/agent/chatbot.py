import os
import re
import sqlite3
import time
from pathlib import Path

import requests
from dotenv import load_dotenv

# Mengambil API Key dari file .env
ROOT_DIR = Path(__file__).resolve().parents[2]
load_dotenv(ROOT_DIR / ".env")

KENARI_API_KEY = os.getenv("KENARI_API_KEY")

try:
    import streamlit as st
    if not KENARI_API_KEY:
        KENARI_API_KEY = st.secrets["KENARI_API_KEY"]
except Exception:
    pass
DB_PATH = ROOT_DIR / "database" / "rasanusa.db"

# Pengaturan API Kenari
KENARI_URL = "https://kenari.id/v1/chat/completions"
MODEL = "glm-4-7-flash:free"

RETRY_STATUS_CODES = {429, 500, 502, 503, 504}


def _bersihkan_riwayat(riwayat):
    """Memastikan riwayat chat hanya berisi pesan valid yang diterima API."""
    hasil = []
    for item in riwayat or []:
        if not isinstance(item, dict):
            continue
        role = item.get("role")
        content = item.get("content")
        if role in ("user", "assistant") and isinstance(content, str) and content.strip():
            hasil.append({"role": role, "content": content.strip()})
    return hasil[-10:]


def _ekstrak_bahan_sederhana(pesan):
    teks = re.sub(r"[^a-zA-Z0-9\s,]", " ", str(pesan or "").lower())
    kata_umum = {
        "aku", "saya", "ada", "dan", "atau", "dengan", "yang", "kira",
        "bikin", "masak", "apa", "ya", "dong", "deh", "punya", "cuman",
        "cuma", "resep", "buat", "untuk", "dari", "di", "ke",
    }
    tokens = [
        k.strip()
        for k in re.split(r"[\s,]+", teks)
        if len(k.strip()) >= 3 and k.strip() not in kata_umum
    ]
    return list(dict.fromkeys(tokens))[:5]


def _fallback_resep_lokal(pesan, alasan_singkat):
    """Fallback ke database SQLite lokal saat API Kenari tidak tersedia."""
    if not DB_PATH.exists():
        return (
            f"{alasan_singkat} Database lokal juga belum ditemukan, jadi coba "
            "kirim ulang beberapa saat lagi ya."
        )

    bahan = _ekstrak_bahan_sederhana(pesan)
    if not bahan:
        return (
            f"{alasan_singkat} Kamu bisa tetap memakai menu **Hitung Porsi** "
            "atau **Variasi Resep** sambil menunggu server Kenari pulih."
        )

    try:
        with sqlite3.connect(DB_PATH) as conn:
            cursor = conn.cursor()
            clauses = " OR ".join(["Title LIKE ? OR Ingredients LIKE ?"] * len(bahan))
            params = []
            for b in bahan:
                pola = f"%{b}%"
                params.extend([pola, pola])

            cursor.execute(
                f"""
                SELECT Title, Category, Ingredients
                FROM recipes
                WHERE {clauses}
                LIMIT 3
                """,
                params,
            )
            rows = cursor.fetchall()
    except sqlite3.Error:
        rows = []

    if not rows:
        return (
            f"{alasan_singkat} Belum ada kecocokan langsung di database lokal "
            f"untuk kata kunci: {', '.join(bahan)}."
        )

    baris_resep = []
    for judul, kategori, bahan_teks in rows:
        ringkas_bahan = str(bahan_teks or "").strip()
        if len(ringkas_bahan) > 160:
            ringkas_bahan = ringkas_bahan[:157].rstrip() + "..."
        baris_resep.append(
            f"- **{judul}** ({kategori or 'Umum'}): {ringkas_bahan}"
        )

    return (
        f"{alasan_singkat} Sebagai alternatif dari database lokal untuk "
        f"**{', '.join(bahan)}**, kamu bisa coba:\n" + "\n".join(baris_resep)
    )


def kirim_pesan_chatbot(pesan, riwayat=None, max_retry=3):
    """
    Mengirim pesan pengguna ke chatbot RasaNusa AI dengan retry & fallback lokal.
    """
    if not KENARI_API_KEY:
        return "API Key Kenari belum ditemukan. Periksa file .env kamu."

    system_prompt = """
Kamu adalah RasaNusa AI, asisten kuliner khas Indonesia.

Tugas kamu:
1. Membantu pengguna menemukan resep makanan Indonesia.
2. Memberikan rekomendasi berdasarkan bahan yang dimiliki pengguna.
3. Menjelaskan bahan dan langkah memasak secara sederhana.
4. Memberikan informasi kuliner dari berbagai daerah Indonesia.
5. Menjawab dalam bahasa Indonesia yang ramah dan mudah dipahami.

Jika pengguna menyebutkan bahan makanan, berikan rekomendasi
masakan yang bisa dibuat dari bahan tersebut.

Jangan mengarang informasi seolah-olah berasal dari database.
""".strip()

    messages = [{"role": "system", "content": system_prompt}]
    messages.extend(_bersihkan_riwayat(riwayat))
    messages.append({"role": "user", "content": str(pesan or "").strip()})

    headers = {
        "Authorization": f"Bearer {KENARI_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": MODEL,
        "messages": messages,
        "temperature": 0.7,
    }

    for percobaan in range(max_retry):
        try:
            response = requests.post(
                KENARI_URL,
                headers=headers,
                json=payload,
                timeout=(10, 60),
            )

            if response.status_code in RETRY_STATUS_CODES:
                if percobaan < max_retry - 1:
                    time.sleep(1.5 * (percobaan + 1))
                    continue
                return _fallback_resep_lokal(
                    pesan,
                    f"Server AI Kenari sedang sibuk ({response.status_code}).",
                )

            response.raise_for_status()
            hasil = response.json()
            jawaban = hasil["choices"][0]["message"]["content"]
            return jawaban

        except requests.exceptions.HTTPError as error:
            status = error.response.status_code if error.response is not None else "HTTP"
            return _fallback_resep_lokal(
                pesan,
                f"Terjadi kesalahan API Kenari ({status}).",
            )
        except requests.exceptions.RequestException:
            if percobaan < max_retry - 1:
                time.sleep(1.5 * (percobaan + 1))
                continue
            return _fallback_resep_lokal(
                pesan,
                "Tidak dapat terhubung ke Kenari saat ini.",
            )
        except (KeyError, IndexError, ValueError):
            return _fallback_resep_lokal(
                pesan,
                "Maaf, respons chatbot belum berhasil diproses.",
            )