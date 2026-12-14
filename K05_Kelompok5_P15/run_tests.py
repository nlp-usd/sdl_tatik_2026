"""Jalankan seluruh kasus uji dan cetak tabel evidence (ID, input, expected, actual, PASS/FAIL, alasan).
  python run_tests.py            -> tabel markdown ke layar
  python run_tests.py --csv evidence/test_results.csv
"""
# ==================== RINGKASAN FILE ====================
# run_tests.py menjalankan SEMUA kasus uji (didefinisikan di tests/cases.py) lalu mencetak tabel bukti
# berformat Markdown: ID | Kategori | Input | Expected | Actual | PASS/FAIL | Alasan.
# Juga mencetak rekap per kategori dan perbandingan engine vs baseline.
# Opsi --csv <file> menyimpan tabel yang sama ke file CSV.
import argparse
# csv: untuk menulis hasil ke file CSV.
import csv
# os: untuk menyusun path.
import os
# sys: jalur impor dan encoding.
import sys
# OrderedDict: dictionary yang menjaga urutan penambahan (dipakai untuk rekap per kategori).
from collections import OrderedDict

# Tambahkan folder tests ke jalur impor agar `import cases` bisa dilakukan.
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "tests"))
# run_all(): jalankan semua tes; baseline_comparison(): bandingkan engine vs baseline.
from cases import baseline_comparison, run_all  # noqa: E402


# Mengamankan teks untuk tabel Markdown: karakter | akan merusak kolom, jadi diberi garis miring terbalik.
def esc(x):
    # Ubah ke string lalu escape.
    return str(x).replace("|", "\\|")


# Fungsi utama.
def main():
    # Paksa output UTF-8.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    # Pengurai argumen.
    ap = argparse.ArgumentParser()
    # Opsi lokasi file CSV hasil (opsional).
    ap.add_argument("--csv", default=None)
    # Baca argumen.
    args = ap.parse_args()
    # Jalankan seluruh kasus uji; hasilnya list objek Result.
    results = run_all()

    # Cetak header tabel Markdown.
    print("| ID | Kategori | Input | Expected | Actual | Hasil | Alasan |")
    # Baris pemisah header tabel Markdown.
    print("|---|---|---|---|---|---|---|")
    # Cetak satu baris tabel untuk setiap tes.
    for r in results:
        # Isi baris: ID, kategori, input, expected, actual, PASS/FAIL, alasan.
        print(f"| {r.test_id} | {esc(r.category)} | {esc(r.input_text)} | {esc(r.expected)} | "
              f"{esc(r.actual)} | {'PASS' if r.passed else 'FAIL'} | {esc(r.reason)} |")
    # Hitung jumlah tes yang lulus (True dihitung 1).
    passed = sum(r.passed for r in results)
    # Cetak total PASS dari seluruh tes.
    print(f"\n**Total: {passed}/{len(results)} PASS**\n")

    # Rekap per kategori: {kategori: [lulus, total]}.
    cats = OrderedDict()
    # Hitung per kategori.
    for r in results:
        # Jika kategori belum ada, buat pasangan awal [0, 0].
        cats.setdefault(r.category, [0, 0])
        # Tambah jumlah lulus.
        cats[r.category][0] += r.passed
        # Tambah jumlah total.
        cats[r.category][1] += 1
    # Header tabel rekap kategori.
    print("| Kategori | PASS/Total |")
    # Pemisah header.
    print("|---|---|")
    # Cetak lulus/total untuk tiap kategori.
    for c, (p, t) in cats.items():
        print(f"| {c} | {p}/{t} |")

    # Bandingkan engine dengan baseline pada kasus statis: baris detail, jumlah benar engine, jumlah benar baseline, total kasus.
    rows, eng_ok, base_ok, n = baseline_comparison()
    # Cetak judul perbandingan.
    print(f"\n**Engine vs baseline sederhana pada {n} kasus statis** "
          f"(baseline = cek daya>kabel>ping>login tanpa validasi/keselamatan)\n")
    # Akurasi engine.
    print(f"- Engine DEVICE-HELP: {eng_ok}/{n} sesuai expected ({100 * eng_ok / n:.0f}%)")
    # Akurasi baseline (diperkirakan lebih rendah).
    print(f"- Baseline          : {base_ok}/{n} sesuai expected ({100 * base_ok / n:.0f}%)")
    # Header tabel kasus yang salah di baseline.
    print("\n| Tes | Expected | Engine | Baseline |")
    # Pemisah header.
    print("|---|---|---|---|")
    # Telusuri semua kasus.
    for tid, exp, eng, base in rows:
        # Tampilkan hanya kasus yang baseline-nya SALAH, untuk menunjukkan kelemahan baseline.
        if base != exp:
            print(f"| {tid} | {exp} | {eng} | **{base}** (salah) |")

    # Jika diminta, simpan juga ke file CSV.
    if args.csv:
        # Buka file. utf-8-sig menambah BOM agar Excel membaca UTF-8 dengan benar.
        with open(args.csv, "w", newline="", encoding="utf-8-sig") as fh:
            # Pembuat baris CSV.
            w = csv.writer(fh)
            # Tulis baris judul kolom.
            w.writerow(["id", "kategori", "input", "expected", "actual", "hasil", "alasan"])
            # Tulis satu baris per tes.
            for r in results:
                # Isi baris data tes.
                w.writerow([r.test_id, r.category, r.input_text, r.expected, r.actual,
                            "PASS" if r.passed else "FAIL", r.reason])
    # Kode keluar 0 jika semua tes lulus, selain itu 1.
    return 0 if passed == len(results) else 1


# Jalankan main() hanya bila file dieksekusi langsung.
if __name__ == "__main__":
    raise SystemExit(main())
