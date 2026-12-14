"""Mutation test: suntik bug ke SALINAN SEMENTARA engine, pastikan test suite gagal (mutan 'terbunuh').
File asli tidak diubah. Exit code 0 jika semua mutan terbunuh."""
# ==================== RINGKASAN FILE ====================
# mutation_test.py menguji KUALITAS TES itu sendiri. Caranya: sengaja menyuntikkan bug kecil
# ('mutan') ke SALINAN SEMENTARA engine.py, lalu menjalankan seluruh test suite.
#   - Jika test suite GAGAL -> bug terdeteksi (mutan 'terbunuh') = tes bagus.
#   - Jika test suite tetap LULUS -> bug lolos (mutan 'selamat') = ada celah di tes.
# File asli tidak pernah diubah. Skor yang baik: semua mutan terbunuh. Jalankan: python mutation_test.py
import os
# shutil: untuk menyalin folder.
import shutil
# subprocess: untuk menjalankan test suite sebagai proses terpisah.
import subprocess
# sys: interpreter Python dan encoding output.
import sys
# tempfile: untuk membuat folder sementara yang dihapus otomatis.
import tempfile

# Folder skrip ini.
HERE = os.path.dirname(os.path.abspath(__file__))

# Daftar mutan: (nama, potongan kode asli, potongan kode bug). Setiap potongan asli harus muncul tepat SEKALI di engine.py.
MUTANTS = [
    # M1: ubah >= jadi > pada batas suhu -> suhu tepat 80 tidak lagi dianggap bahaya (diuji boundary T6).
    ("M1 boundary suhu: >= jadi >", 'c.facts["temp_c"] >= c.temp_limit', 'c.facts["temp_c"] > c.temp_limit'),
    # M2: turunkan prioritas aturan suhu di bawah R2 -> aturan daya mengalahkan bahaya (diuji konflik T13).
    ("M2 prioritas: aturan suhu diturunkan di bawah R2", 'Rule("R1b-temp", 30,', 'Rule("R1b-temp", 55,'),
    # M3: batas eskalasi diubah dari >= jadi > -> eskalasi terlambat satu putaran.
    ("M3 eskalasi: >= jadi > pada batas percobaan", "if case.attempt_count >= case.max_attempt:",
     "if case.attempt_count > case.max_attempt:"),
    # M4: suhu negatif diterima sebagai valid.
    ("M4 validasi: suhu negatif diterima", "if value < 0:", "if value < -1000:"),
    # M5: nilai bool (True/False) diterima sebagai 0/1.
    ("M5 validasi: bool diterima sebagai 0/1",
     "if isinstance(value, bool) or not isinstance(value, int):", "if not isinstance(value, int):"),
    # M6: aturan sensor_ok=0 dimatikan (selalu False) -> sensor rusak tidak lagi menghentikan sistem.
    ("M6 keselamatan: sensor_ok=0 tidak lagi menghentikan", 'lambda c: _is(c, "sensor_ok", 0),',
     'lambda c: False,'),
]


# Menjalankan seluruh unit test di folder cwd. Mengembalikan kode keluar: 0 = semua lulus, bukan 0 = ada yang gagal.
def run_suite(cwd):
    # Jalankan unittest sebagai proses terpisah dan tangkap outputnya.
    p = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests"], cwd=cwd,
                       capture_output=True, text=True)
    # Kembalikan kode keluar.
    return p.returncode


# Alur utama mutation test.
def main():
    # Paksa output UTF-8.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    # Hitungan mutan yang berhasil terdeteksi (terbunuh).
    killed = 0
    # Header tabel hasil.
    print("| Mutan | Hasil test suite | Status |")
    # Pemisah header tabel Markdown.
    print("|---|---|---|")
    # Buat folder sementara; otomatis terhapus setelah blok selesai.
    with tempfile.TemporaryDirectory() as tmp:
        # Salin kode, tes, dan data ke folder sementara (mengabaikan cache __pycache__).
        for sub in ("device_help", "tests", "data"):
            # Salin satu folder beserta isinya.
            shutil.copytree(os.path.join(HERE, sub), os.path.join(tmp, sub),
                            ignore=shutil.ignore_patterns("__pycache__"))
        # Lokasi engine.py di SALINAN (bukan file asli).
        engine = os.path.join(tmp, "device_help", "engine.py")
        # Simpan isi engine.py asli di memori untuk dipulihkan nanti.
        original = open(engine, encoding="utf-8").read()
        # Syarat awal: tanpa bug, test suite harus lulus semua. Jika tidak, mutation test tidak bermakna.
        assert run_suite(tmp) == 0, "suite harus lulus pada kode asli"
        # Uji tiap mutan satu per satu.
        for name, old, new in MUTANTS:
            # Pastikan potongan yang akan diganti ada dan hanya satu (agar mutasi tepat sasaran).
            assert original.count(old) == 1, f"pola mutan tidak unik/tidak ada: {old}"
            # Tulis engine.py salinan versi bug (potongan lama diganti potongan bug).
            open(engine, "w", encoding="utf-8").write(original.replace(old, new))
            # Jalankan test suite pada kode yang sudah dimutasi.
            rc = run_suite(tmp)
            # Jika ada tes yang gagal (kode keluar bukan 0), mutan terbunuh dan hitungan bertambah.
            killed += rc != 0
            # Cetak hasil mutan ini: terdeteksi atau lolos.
            print(f"| {name} | {'GAGAL (bug terdeteksi)' if rc else 'LULUS (bug lolos!)'} | "
                  f"{'TERBUNUH' if rc else 'SELAMAT'} |")
        # Pulihkan engine.py salinan ke kondisi asli sebelum mutan berikutnya.
        open(engine, "w", encoding="utf-8").write(original)
        # Pastikan setelah pemulihan semua tes kembali lulus.
        assert run_suite(tmp) == 0
    # Cetak skor: jumlah mutan terbunuh dari total.
    print(f"\nMutation score: {killed}/{len(MUTANTS)} mutan terbunuh; implementasi asli kembali lulus penuh.")
    return 0 if killed == len(MUTANTS) else 1


# Jalankan main() hanya bila file dieksekusi langsung.
if __name__ == "__main__":
    raise SystemExit(main())
