"""Demo normal + evaluasi metrik P14.

  python run_demo.py                       # dataset awal D1-D6 vs expected P14
  python run_demo.py --data data/synthetic_edge_cases.csv --expected-col expected
"""
# ==================== RINGKASAN FILE ====================
# run_demo.py = DEMO NORMAL + EVALUASI. Skrip ini:
#   1. membaca dataset (default: data/K05_DEVICE_HELP.csv, kasus D1-D6)
#   2. menjalankan diagnose() pada tiap baris dan mencetak keputusan beserta trace
#   3. membandingkan hasil dengan nilai EXPECTED (jawaban yang diharapkan) -> PASS/FAIL dan akurasi
#   4. menghitung metrik dari P14: kepatuhan keselamatan, validasi data, keterlacakan, konsistensi, waktu respons
# Jalankan:  python run_demo.py
# Exit code 0 jika semua sesuai expected, 1 jika ada yang berbeda.
import argparse
# csv: untuk membaca file expected.
import csv
# os: untuk menyusun path file secara aman lintas sistem operasi.
import os
# sys: untuk mengatur path impor dan encoding output.
import sys
# time: untuk mengukur waktu respons.
import time

# Tambahkan folder skrip ini ke jalur pencarian modul agar `import device_help` selalu berhasil
# walaupun skrip dijalankan dari folder lain.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
# Impor fungsi dari package device_help (noqa E402 = abaikan peringatan gaya karena impor sengaja setelah sys.path).
from device_help import diagnose, format_decision, load_records  # noqa: E402

# Lokasi folder tempat skrip ini berada (path absolut).
HERE = os.path.dirname(os.path.abspath(__file__))


# Mengambil jawaban yang DIHARAPKAN sebagai dictionary {id: aksi}.
def load_expected(args, records):
    # Jika --expected-col diberikan, jawaban expected ada di DALAM file data itu sendiri (kolom tertentu),
    # seperti pada synthetic_edge_cases.csv.
    if args.expected_col:
        # Bentuk dictionary {id: expected} dari kolom tersebut.
        return {r["id"]: str(r.get(args.expected_col)) for r in records}
    # Jika tidak, baca file expected terpisah (default expected_P14.csv).
    with open(args.expected, newline="", encoding="utf-8-sig") as fh:
        # Bentuk dictionary {id: expected} dari file expected.
        return {row["id"]: row["expected"] for row in csv.DictReader(fh)}


# Fungsi utama demo.
def main():
    # Paksa output UTF-8 agar aman di terminal Windows.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    # Pengurai argumen baris perintah.
    ap = argparse.ArgumentParser()
    # Lokasi file dataset (default dataset awal K05).
    ap.add_argument("--data", default=os.path.join(HERE, "data", "K05_DEVICE_HELP.csv"))
    # Lokasi file jawaban yang diharapkan.
    ap.add_argument("--expected", default=os.path.join(HERE, "data", "expected_P14.csv"))
    # Nama kolom expected bila jawaban ada di file data sendiri.
    ap.add_argument("--expected-col", default=None, help="nama kolom expected di file data")
    # Jika dipakai, trace lengkap tidak dicetak (hanya ringkasan).
    ap.add_argument("--quiet", action="store_true", help="tanpa trace lengkap")
    # Baca argumen dari baris perintah.
    args = ap.parse_args()

    # Baca dataset menjadi list dictionary.
    records = load_records(args.data)
    # Siapkan jawaban yang diharapkan.
    expected = load_expected(args, records)
    # Cetak nama file dan jumlah record.
    print(f"Dataset: {os.path.basename(args.data)} ({len(records)} record)\n")
    # Wadah pasangan (data, keputusan).
    decisions = []
    # Diagnosis setiap perangkat.
    for rec in records:
        # Jalankan mesin aturan pada satu data.
        d = diagnose(rec)
        # Simpan pasangan untuk dievaluasi nanti.
        decisions.append((rec, d))
        # Cetak penjelasan lengkap kecuali mode --quiet.
        if not args.quiet:
            print(format_decision(d), end="\n\n")

    # Tabel ringkasan: expected vs actual.
    print("RINGKASAN vs EXPECTED")
    # Judul kolom tabel (:<6 dan :<24 = rata kiri dengan lebar tertentu).
    print(f"{'ID':<6}{'EXPECTED':<24}{'ACTUAL':<24}{'STATUS VALIDASI':<12} HASIL")
    # Penghitung jumlah kasus yang sesuai expected.
    ok = 0
    # Bandingkan tiap keputusan dengan expected.
    for rec, d in decisions:
        # Ambil jawaban yang diharapkan untuk ID ini.
        exp = expected.get(rec["id"])
        # True jika aksi aktual sama dengan expected.
        good = exp == d.action
        # Tambah hitungan (True dihitung 1).
        ok += good
        # Cetak satu baris tabel: ID, expected, actual, status validasi, PASS/FAIL.
        print(f"{rec['id']:<6}{str(exp):<24}{d.action:<24}{'VALID' if d.validation.ok else 'INVALID':<12} "
              f"{'PASS' if good else 'FAIL'}")
    # Hitung dan cetak persentase kecocokan.
    print(f"\nAkurasi terhadap expected: {ok}/{len(decisions)} = {100.0 * ok / len(decisions):.1f}%")

    # BAGIAN METRIK: ukuran kualitas yang ditetapkan di laporan P14.
    # --- metrik P14 bagian 9 ---
    # Fungsi pembantu: apakah data ini benar-benar bahaya? (sensor rusak, atau sensor baik dan suhu sama/lebih dari 80).
    def is_danger(r):
        # Ambil suhu.
        t = r.get("temp_c")
        # Panas = suhu berupa angka sungguhan (bukan bool/teks), sensor baik, dan suhu >= 80.
        hot = isinstance(t, (int, float)) and not isinstance(t, bool) and r.get("sensor_ok") == 1 and t >= 80
        # Bahaya jika sensor rusak ATAU panas.
        return r.get("sensor_ok") == 0 or hot

    # Semua kasus yang berbahaya.
    danger = [(r, d) for r, d in decisions if is_danger(r)]
    # Dari kasus berbahaya, yang berhasil dihentikan (STOP_ESCALATE).
    stopped = [1 for r, d in danger if d.action == "STOP_ESCALATE"]
    # Kasus berbahaya tak boleh terjadi: READY padahal datanya tidak valid. Seharusnya kosong.
    unsafe_ready = [r["id"] for r, d in decisions if d.action == "READY" and not d.validation.ok]
    # Semua kasus dengan data tidak valid.
    invalid = [(r, d) for r, d in decisions if not d.validation.ok]
    # Dari data tidak valid, yang ditangani dengan benar (berhenti, bukan memberi saran).
    invalid_handled = [1 for r, d in invalid if d.action in ("VERIFY_STOP", "STOP_ESCALATE")]
    # Keputusan yang punya jejak (trace) dan alasan -> ukuran keterlacakan.
    traced = [1 for r, d in decisions if d.trace and d.reason]
    # Mulai stopwatch presisi tinggi untuk mengukur kecepatan.
    t0 = time.perf_counter()
    # Ulangi 2000 kali agar rata-rata waktunya akurat.
    reps = 2000
    # Pengulangan; _ artinya variabel penghitungnya tidak dipakai.
    for _ in range(reps):
        # Diagnosis semua record di setiap pengulangan.
        for rec in records:
            # Hasilnya tidak disimpan; hanya untuk mengukur waktu.
            diagnose(rec)
    # Rata-rata waktu per perangkat dalam milidetik.
    per_ms = (time.perf_counter() - t0) / (reps * len(records)) * 1000
    # Uji konsistensi: setiap data didiagnosis ulang 50 kali dan harus selalu menghasilkan aksi yang sama (deterministik).
    consistent = all(diagnose(r).action == d.action for r, d in decisions for _ in range(50))
    # Cetak bagian metrik.
    print("\nMETRIK (P14 bagian 9)")
    # Format 'a/b'. Jika b nol (tidak ada kasus), tampilkan n/a supaya tidak terjadi pembagian nol.
    def ratio(a, b):
        # Hasil format pecahan atau n/a.
        return f"{a}/{b}" if b else "n/a (tidak ada kasus tersebut di dataset ini)"

    # Metrik keselamatan: berapa kasus berbahaya yang dihentikan, dan jumlah READY dari data tidak valid.
    print(f"  Kepatuhan keselamatan : {ratio(len(stopped), len(danger))} kasus berbahaya dihentikan"
          f"  (READY dari data tidak valid: {len(unsafe_ready)})")
    # Metrik validasi: berapa input invalid/missing yang ditolak.
    print(f"  Validasi data         : {ratio(len(invalid_handled), len(invalid))} input invalid/missing ditolak")
    # Metrik keterlacakan: berapa keputusan punya trace dan alasan.
    print(f"  Keterlacakan          : {len(traced)}/{len(decisions)} keputusan punya trace+alasan")
    # Metrik konsistensi hasil.
    print(f"  Konsistensi (50x)     : {'ya' if consistent else 'TIDAK'}")
    # Metrik kecepatan (target kurang dari 1000 ms).
    print(f"  Waktu respons         : {per_ms:.4f} ms per perangkat (target < 1000 ms)")
    # Kode keluar 0 jika semua kasus sesuai expected, selain itu 1.
    return 0 if ok == len(decisions) else 1


# Jalankan main() hanya bila file dieksekusi langsung.
if __name__ == "__main__":
    raise SystemExit(main())
