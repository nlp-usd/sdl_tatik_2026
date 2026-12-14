"""Bukti revisi berbasis evidence (Modul 15 soal 7): hasil SEBELUM revisi (engine_v1_snapshot.py,
persis urutan aturan P14) vs SESUDAH revisi (device_help/engine.py) pada counterexample yang sama."""
# ==================== RINGKASAN FILE ====================
# revision_evidence.py membuktikan bahwa revisi di P15 BENAR-BENAR memperbaiki kelemahan.
# Skrip membandingkan engine versi 1 (revision/engine_v1_snapshot.py, SEBELUM revisi) dengan
# engine versi final (device_help/engine.py, SESUDAH revisi) pada data tantangan yang sama
# (counterexample), lalu mencetak tabel PASS/FAIL dan trace perbandingannya.
# Jalankan:  python revision_evidence.py
import importlib.util
# os: menyusun path.
import os
# sys: jalur impor dan encoding.
import sys

# Folder skrip ini.
HERE = os.path.dirname(os.path.abspath(__file__))
# Pastikan package device_help bisa diimpor.
sys.path.insert(0, HERE)
# Engine versi final (SESUDAH), diberi nama alias *_v2.
from device_help import diagnose as diagnose_v2, format_decision as fmt_v2  # noqa: E402


# Memuat file engine_v1_snapshot.py sebagai modul terpisah (karena namanya tidak berada di package).
def load_v1():
    # Buat 'spesifikasi' modul dari lokasi file snapshot.
    spec = importlib.util.spec_from_file_location("engine_v1", os.path.join(HERE, "revision", "engine_v1_snapshot.py"))
    # Buat objek modul kosong dari spesifikasi tersebut.
    mod = importlib.util.module_from_spec(spec)
    # Daftarkan modul agar fitur seperti dataclass di dalamnya bisa menemukannya.
    sys.modules["engine_v1"] = mod
    # Jalankan isi file snapshot sehingga fungsi-fungsinya tersedia di `mod`.
    spec.loader.exec_module(mod)
    # Kembalikan modul versi 1.
    return mod


# Membuat dictionary data perangkat singkat: (id, sensor_ok, temp_c, power_led, link_led, ping_ok, auth_ok).
def rec(i, s, t, p, l, pg, a):
    return {"id": i, "sensor_ok": s, "temp_c": t, "power_led": p, "link_led": l, "ping_ok": pg, "auth_ok": a}


# Data tantangan (counterexample): (ID tes, data, aksi yang seharusnya, catatan).
# T16, T17, T18 = kasus di mana versi 1 SALAH (bahaya pasti tertutup oleh data lain yang rusak).
# T19, T9, T13   = regresi: kasus yang sudah benar harus tetap benar setelah revisi.
COUNTEREXAMPLES = [
    # Suhu 85 (pasti bahaya) tetapi power_led None. Seharusnya STOP_ESCALATE, bukan VERIFY_STOP.
    ("T16", rec("T16", 1, 85, None, 1, 1, 1), "STOP_ESCALATE", "suhu 85 PASTI berbahaya, power_led rusak"),
    # sensor_ok=0 (pasti rusak) tetapi suhu tidak terbaca.
    ("T17", rec("T17", 0, None, 1, 1, 1, 1), "STOP_ESCALATE", "sensor_ok=0 PASTI rusak, suhu tak terbaca"),
    # sensor_ok=0 tetapi ping_ok tidak terbaca.
    ("T18", rec("T18", 0, 40, 1, 1, None, 1), "STOP_ESCALATE", "sensor_ok=0 PASTI rusak, ping_ok tak terbaca"),
    # Regresi: suhu aman tetapi satu indikator None -> tetap VERIFY_STOP.
    ("T19", rec("T19", 1, 40, 1, 1, None, 1), "VERIFY_STOP", "regresi: indikator None pada suhu aman tetap VERIFY_STOP"),
    # Regresi: sensor_ok=2 (di luar domain) -> tetap VERIFY_STOP.
    ("T9", rec("T9", 2, 40, 1, 1, 1, 1), "VERIFY_STOP", "regresi: sensor_ok=2 tetap VERIFY_STOP"),
    # Regresi: banyak gangguan plus suhu 85 -> tetap STOP_ESCALATE.
    ("T13", rec("T13", 1, 85, 0, 0, 0, 0), "STOP_ESCALATE", "regresi: konflik tetap STOP_ESCALATE"),
]


# Mencetak laporan perbandingan sebelum vs sesudah revisi.
def main():
    # Paksa output UTF-8.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    # Muat engine versi 1.
    v1 = load_v1()
    # Judul laporan (format Markdown).
    print("# Revisi berbasis bukti\n")
    # Jelaskan kelemahan versi 1: validasi SEMUA field dilakukan sebelum aturan keselamatan,
    # sehingga satu field tak relevan yang rusak bisa menutupi bahaya yang sudah pasti.
    print("Kelemahan: R1a (P14) memvalidasi SEMUA field sebelum aturan keselamatan, sehingga satu field tak "
          "relevan yang rusak menutupi bahaya yang sudah pasti.\n")
    # Header tabel perbandingan.
    print("| Tes | Expected | Sebelum revisi (v1) | Sesudah revisi (v2) | Catatan |")
    # Pemisah header.
    print("|---|---|---|---|---|")
    # Untuk setiap kasus tantangan.
    for tid, r, exp, note in COUNTEREXAMPLES:
        # Aksi dari versi 1 (sebelum revisi).
        a1 = v1.diagnose(r).action
        # Aksi dari versi final (sesudah revisi).
        a2 = diagnose_v2(r).action
        # Cetak baris tabel; PASS jika sama dengan expected, FAIL (ditebalkan) jika tidak.
        print(f"| {tid} | {exp} | {a1} {'PASS' if a1 == exp else '**FAIL**'} | "
              f"{a2} {'PASS' if a2 == exp else '**FAIL**'} | {note} |")
    # Ambil data kasus T16 untuk ditampilkan trace lengkapnya.
    r = COUNTEREXAMPLES[0][1]
    # Trace versi 1: terlihat aturan R1a menutupi bahaya.
    print("\n## Trace T16 sebelum revisi\n```")
    # Cetak penjelasan versi 1.
    print(v1.format_decision(v1.diagnose(r)))
    # Trace versi final: bahaya terdeteksi lebih dulu.
    print("```\n\n## Trace T16 sesudah revisi\n```")
    # Cetak penjelasan versi final.
    print(fmt_v2(diagnose_v2(r)))
    print("```")


# Jalankan main() hanya bila file dieksekusi langsung.
if __name__ == "__main__":
    main()
