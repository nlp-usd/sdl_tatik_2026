"""Hasilkan seluruh file bukti ke folder evidence/ dari kondisi bersih.  python make_evidence.py"""
# ==================== RINGKASAN FILE ====================
# make_evidence.py = 'satu tombol' untuk membuat SEMUA file bukti di folder evidence/.
# Ia menjalankan skrip-skrip lain satu per satu, lalu menyimpan keluarannya ke file bukti.
# Jalankan:  python make_evidence.py
import os
# subprocess: untuk menjalankan skrip Python lain sebagai proses terpisah.
import subprocess
# sys: untuk memakai interpreter Python yang sama (sys.executable) dan kode keluar.
import sys

# Folder skrip ini.
HERE = os.path.dirname(os.path.abspath(__file__))
# Folder tujuan file bukti (evidence).
EV = os.path.join(HERE, "evidence")
# Buat folder evidence bila belum ada (exist_ok=True: tidak error jika sudah ada).
os.makedirs(EV, exist_ok=True)

# Daftar pekerjaan: (nama file keluaran, perintah yang dijalankan).
JOBS = [
    # Trace keputusan dataset awal D1-D6.
    ("01_trace_dataset_awal.txt", ["run_demo.py"]),
    # Hasil pada dataset sintetis edge case (mode ringkas).
    ("02_dataset_sintetis_edge_cases.txt", ["run_demo.py", "--quiet", "--data", "data/synthetic_edge_cases.csv",
                                           "--expected-col", "expected"]),
    # Tabel semua kasus uji; juga menyimpan CSV.
    ("03_tabel_tes_actual.md", ["run_tests.py", "--csv", "evidence/test_results.csv"]),
    # Bukti gangguan dan pemulihan.
    ("04_fault_injection.txt", ["fault_injection.py"]),
    # Bukti revisi: sebelum vs sesudah.
    ("05_revisi_sebelum_sesudah.md", ["revision_evidence.py"]),
    # Hasil mutation test.
    ("06_mutation_test.md", ["mutation_test.py"]),
    # Keluaran unit test (verbose).
    ("07_unittest_output.txt", ["-m", "unittest", "discover", "-s", "tests", "-v"]),
]

# Penanda apakah ada pekerjaan yang gagal.
failed = False
# Jalankan setiap pekerjaan.
for out, cmd in JOBS:
    # Jalankan skrip dan tangkap output-nya. cwd=HERE agar path relatif di dalam skrip benar.
    p = subprocess.run([sys.executable] + cmd, cwd=HERE, capture_output=True, text=True, encoding="utf-8")
    # Gabungkan output normal dengan pesan error (jika ada).
    text = p.stdout + (("\n[stderr]\n" + p.stderr) if p.stderr.strip() else "")
    # Simpan ke file bukti.
    with open(os.path.join(EV, out), "w", encoding="utf-8") as fh:
        # Tulis isinya.
        fh.write(text)
    # Tentukan label OK atau GAGAL dari kode keluar (0 = sukses).
    status = "OK " if p.returncode == 0 else "GAGAL"
    # Catat jika ada yang gagal (operator |= adalah OR).
    failed |= p.returncode != 0
    # Cetak status tiap file.
    print(f"[{status}] {out}")
# Pesan akhir sesuai ada/tidaknya kegagalan.
print("\nSemua bukti dibuat di evidence/" if not failed else "\nADA YANG GAGAL - periksa evidence/")
# Keluar dengan kode 1 jika ada yang gagal.
sys.exit(1 if failed else 0)
