"""Pembaca dataset CSV Kxx secara konsisten (BOM, CRLF, token kosong/None/unknown)."""
# ==================== RINGKASAN FILE ====================
# loader.py bertugas MEMBACA file CSV dataset perangkat lalu mengubahnya menjadi daftar
# dictionary Python yang siap diberikan ke diagnose().
# Yang ditangani:
#   - BOM (karakter tak terlihat di awal file CSV buatan Excel/Windows)
#   - akhir baris CRLF (gaya Windows)
#   - nilai kosong atau bertuliskan None/unknown/NA dan sejenisnya -> dijadikan None (data tidak tersedia)
# Prinsip: nilai yang tidak bisa dibaca TIDAK dipaksa menjadi angka; biarkan validasi yang menolaknya.
from __future__ import annotations

# csv: pustaka standar Python untuk membaca file CSV.
import csv
# Type hint saja.
from typing import Any, Dict, List

# Daftar kolom wajib diambil dari engine.py supaya loader dan engine selalu sepakat.
from .engine import REQUIRED_FIELDS

# Kumpulan teks (huruf kecil) yang dianggap sebagai 'data tidak ada'. Teks kosong, none, null, nan, na, n/a, unknown, ?, dan -.
MISSING_TOKENS = {"", "none", "null", "nan", "na", "n/a", "unknown", "?", "-"}


# Mengubah satu teks (dari CSV atau argumen CLI) menjadi None, int, float, atau string apa adanya.
def parse_value(text: Any) -> Any:
    """Ubah teks CSV/CLI menjadi None, int, float, atau string apa adanya.

    Nilai yang tidak dapat dibaca TIDAK dipaksa menjadi angka; string tetap string
    sehingga validasi akan menolaknya.
    """
    # Sudah None -> tetap None.
    if text is None:
        return None
    # Ubah ke string, buang spasi di tepi, dan buang karakter BOM (\ufeff) di awal bila ada.
    s = str(text).strip().lstrip("\ufeff")
    # Teks termasuk token 'tidak ada' (tanpa membedakan huruf besar/kecil) -> None.
    if s.lower() in MISSING_TOKENS:
        return None
    # Coba baca sebagai bilangan bulat dulu (mis. '1' -> 1).
    try:
        # Berhasil -> kembalikan int.
        return int(s)
    # Gagal sebagai int (mis. '79.9') -> lanjut mencoba float.
    except ValueError:
        # Tidak melakukan apa-apa; lanjut ke percobaan berikutnya.
        pass
    # Coba baca sebagai bilangan desimal (mis. '79.9' -> 79.9).
    try:
        # Berhasil -> kembalikan float.
        return float(s)
    # Bukan angka sama sekali (mis. 'abc').
    except ValueError:
        # Kembalikan sebagai teks apa adanya; validasi di engine.py yang akan menolaknya (tidak dipaksa jadi angka).
        return s


# Membaca seluruh file CSV dan mengembalikan list dictionary, satu dictionary per baris perangkat.
def load_records(path: str) -> List[Dict[str, Any]]:
    # Buka file. encoding utf-8-sig otomatis membuang BOM; newline='' membuat modul csv menangani CRLF/LF dengan benar.
    # Blok 'with' menutup file otomatis.
    with open(path, newline="", encoding="utf-8-sig") as fh:
        # DictReader membaca tiap baris sebagai dictionary dengan nama kolom dari baris header.
        reader = csv.DictReader(fh)
        # Ambil nama kolom header dan buang spasi di tepinya.
        header = [h.strip() for h in (reader.fieldnames or [])]
        # Cari kolom wajib (id + semua REQUIRED_FIELDS) yang tidak ada di header.
        missing = [c for c in ("id",) + REQUIRED_FIELDS if c not in header]
        # Jika ada kolom wajib yang hilang, hentikan dengan ValueError yang menyebut nama kolomnya
        # (file CSV-nya salah format, bukan sekadar nilai kosong).
        if missing:
            raise ValueError(f"kolom wajib tidak ada di {path}: {', '.join(missing)}")
        # Wadah hasil.
        records = []
        # Proses setiap baris data.
        for row in reader:
            # Ubah semua nilai sel lewat parse_value() dan bersihkan spasi pada nama kolom.
            rec = {(k or "").strip(): parse_value(v) for k, v in row.items()}
            # ID dibiarkan sebagai teks (bukan diparse jadi angka); jika kosong jadi None.
            rec["id"] = str(row.get("id", "")).strip() or None
            # Simpan baris ini ke daftar hasil.
            records.append(rec)
    # Kembalikan semua baris yang sudah diparse.
    return records
