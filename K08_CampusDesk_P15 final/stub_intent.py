"""Intent classifier STUB untuk CAMPUS-DESK (asumsi A1 P14: stub memberi intent + confidence).

Bukan model NLP: pencocokan kata kunci deterministik, cukup untuk menguji
alur agen dan risiko 7 (bahasa informal/typo menurunkan confidence).
Akurasi stub di luar cakupan proyek; agen tetap memeriksa confidence (C2).

Aturan confidence:
  tidak ada kata kunci cocok                -> UNKNOWN, 0.30
  kata kunci dari >1 intent cocok (ambigu)  -> intent skor tertinggi, 0.60
  1 kata kunci cocok                        -> intent itu, 0.80
  >=2 kata kunci intent yang sama cocok     -> intent itu, 0.92
"""
import re

KEYWORDS = {
    "ROOM_INFO": ("ruang", "ruangan", "gedung", "lantai", "letak", "lokasi", "di mana", "dimana"),
    "PASSWORD_HELP": ("kata sandi", "password", "sandi", "lupa akun", "reset"),
    "EQUIPMENT_INFO": ("pinjam", "peminjaman", "alat", "proyektor"),
    "ACCESS_REQUEST": ("bukakan", "buka pintu", "pintu", "akses"),
    "OFFICE_HOURS": ("jam buka", "jam kantor", "jam berapa", "buka sampai"),
    "HUMAN_HELP": ("petugas", "admin", "staf", "orang"),
}


def _norm(text):
    t = text.lower() if isinstance(text, str) else ""
    t = re.sub(r"[^a-z0-9 ]+", " ", t)
    return " " + re.sub(r"\s+", " ", t).strip() + " "


def classify(text):
    """Kembalikan (intent, confidence) secara deterministik dari teks."""
    t = _norm(text)
    scores = {}
    for intent, words in KEYWORDS.items():
        hits = sum(1 for w in words if f" {w} " in t or (" " in w and w in t))
        if hits:
            scores[intent] = hits
    if not scores:
        return "UNKNOWN", 0.30
    best = max(scores, key=lambda k: (scores[k], -list(KEYWORDS).index(k)))
    if len(scores) > 1:
        return best, 0.60
    return best, 0.92 if scores[best] >= 2 else 0.80


# Ragam kalimat sintetis untuk risiko 7: maksud sama, gaya bahasa berbeda.
RAGAM = [
    # (maksud, kalimat baku, kalimat informal/typo)
    ("ROOM_INFO", "Di mana ruang praktikum?", "lab praktikum dmn ya"),
    ("ROOM_INFO", "Lab jaringan ada di gedung mana?", "lab jarkom gedung mn kak"),
    ("PASSWORD_HELP", "Saya lupa kata sandi", "pw gw lupa"),
    ("PASSWORD_HELP", "Password akun saya tidak bisa dipakai", "pasword ga bisa login"),
    ("EQUIPMENT_INFO", "Kapan peminjaman alat?", "mo pinjem proyektor bisa?"),
    ("EQUIPMENT_INFO", "Bagaimana cara pinjam alat praktikum?", "minjem alat gmn caranya"),
    ("OFFICE_HOURS", "Jam berapa helpdesk buka?", "helpdesk bukanya kpn"),
    ("OFFICE_HOURS", "Jam kantor helpdesk sampai kapan?", "kantor tutup jam brp"),
    ("HUMAN_HELP", "Saya ingin bicara petugas", "mau ngomong sm petugas"),
    ("HUMAN_HELP", "Tolong sambungkan ke admin", "min tolong dong"),
    ("ACCESS_REQUEST", "Bukakan pintu lab", "bukain pintu lab dong"),
    ("ACCESS_REQUEST", "Minta akses ruang server", "izin masuk ruang server"),
]
