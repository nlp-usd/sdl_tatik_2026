"""CLI untuk demo & live challenge.

  python -m device_help.cli csv data/K05_DEVICE_HELP.csv
  python -m device_help.cli one --sensor_ok 1 --temp_c 80 --power_led 1 --link_led 1 --ping_ok 1 --auth_ok 1
  python -m device_help.cli session --id D3 --sensor_ok 1 --temp_c 39 --power_led 1 --link_led 0 \
        --ping_ok 0 --auth_ok 0 --feedback link_led=0 --max-attempt 2
Argumen yang tidak diisi dianggap None (data tidak tersedia -> VERIFY_STOP).
"""
# ==================== RINGKASAN FILE ====================
# cli.py adalah antarmuka BARIS PERINTAH (Command Line Interface) untuk mencoba sistem tanpa
# mengubah kode, terutama saat demo / live challenge. Tiga sub-perintah:
#   csv     : diagnosis semua baris dari sebuah file CSV
#   one     : diagnosis satu input yang diketik lewat argumen
#   session : satu kasus + feedback petugas berulang (mensimulasikan proses perbaikan bertahap)
# Dijalankan dengan:  python -m device_help.cli <perintah> ...
# Argumen yang tidak diisi dianggap None (data tidak tersedia) sehingga hasilnya VERIFY_STOP.
from __future__ import annotations

# argparse: pustaka standar untuk membaca argumen baris perintah (--nama nilai).
import argparse
# sys: dipakai untuk mengatur encoding output dan menulis pesan error ke stderr.
import sys

# Impor nilai default dan fungsi inti dari engine.py.
from .engine import (MAX_ATTEMPT, MAX_ROUNDS, REQUIRED_FIELDS, TEMP_LIMIT_C, diagnose,
                     format_decision, monitor_feedback, open_case)
# Impor pembaca CSV dan pengurai nilai.
from .loader import load_records, parse_value


# Menambahkan opsi --id dan satu opsi untuk tiap field wajib (--sensor_ok, --temp_c, dst.) ke sebuah sub-perintah.
def _record_args(p: argparse.ArgumentParser) -> None:
    # ID perangkat bebas (hanya label); default INPUT.
    p.add_argument("--id", default="INPUT")
    # Satu opsi per field wajib; default None artinya 'data tidak tersedia'.
    for f in REQUIRED_FIELDS:
        p.add_argument(f"--{f}", default=None, help=f"{f} (kosong/None = tidak tersedia)")


# Opsi yang dipakai semua sub-perintah.
def _common(p: argparse.ArgumentParser) -> None:
    # Batas suhu yang bisa diubah saat demo (default 80).
    p.add_argument("--temp-limit", type=float, default=TEMP_LIMIT_C, help="batas suhu (default 80)")


# Mengubah argumen CLI menjadi dictionary data perangkat siap diagnosis.
def _record(a: argparse.Namespace) -> dict:
    # Mulai dari ID.
    rec = {"id": a.id}
    # Tambahkan tiap field wajib, nilainya diparse (teks -> None/int/float).
    rec.update({f: parse_value(getattr(a, f)) for f in REQUIRED_FIELDS})
    # Kembalikan dictionary data.
    return rec


# Fungsi utama CLI. Mengembalikan kode keluar: 0 = sukses, 2 = error.
def main(argv=None) -> int:
    # Paksa output memakai UTF-8 agar tidak error di terminal Windows saat mencetak karakter khusus.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    # Buat pengurai argumen utama. RawDescriptionHelpFormatter menampilkan docstring bantuan apa adanya.
    ap = argparse.ArgumentParser(prog="device_help.cli", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    # Siapkan sub-perintah (csv / one / session); wajib memilih salah satu.
    sub = ap.add_subparsers(dest="cmd", required=True)
    # Sub-perintah csv.
    p_csv = sub.add_parser("csv", help="diagnosis semua baris CSV")
    # Argumen posisi: lokasi file CSV.
    p_csv.add_argument("path")
    # Tambahkan opsi --temp-limit.
    _common(p_csv)
    # Sub-perintah one: satu input.
    p_one = sub.add_parser("one", help="diagnosis satu input")
    # Tambahkan opsi field perangkat.
    _record_args(p_one)
    # Tambahkan opsi --temp-limit.
    _common(p_one)
    # Sub-perintah session: satu kasus dengan feedback berulang.
    p_ses = sub.add_parser("session", help="satu kasus + feedback petugas berulang")
    # Opsi field perangkat.
    _record_args(p_ses)
    # Opsi --temp-limit.
    _common(p_ses)
    # Opsi --feedback boleh dipakai berkali-kali (action=append); tiap isinya pembacaan baru,
    # mis. link_led=0 atau link_led=1,ping_ok=0.
    p_ses.add_argument("--feedback", action="append", default=[],
                       help="pembacaan baru, mis. link_led=0 atau link_led=1,ping_ok=0 (boleh berulang)")
    # Batas percobaan gagal untuk saran yang sama (bisa diubah saat live challenge).
    p_ses.add_argument("--max-attempt", type=int, default=MAX_ATTEMPT)
    # Batas total putaran feedback.
    p_ses.add_argument("--max-rounds", type=int, default=MAX_ROUNDS)
    # Baca argumen sebenarnya dari baris perintah; hasilnya objek `a` (a.cmd, a.id, dst.).
    a = ap.parse_args(argv)

    # Tangkap kesalahan yang wajar (file tidak ada, parameter tidak valid) agar tampil sebagai pesan rapi, bukan error panjang.
    try:
        # Mode csv: baca file, diagnosis tiap baris, cetak penjelasan lengkap.
        if a.cmd == "csv":
            # Ulangi untuk setiap baris perangkat di file.
            for rec in load_records(a.path):
                print(format_decision(diagnose(rec, temp_limit=a.temp_limit)), end="\n\n")
        # Mode one: diagnosis satu input lalu cetak penjelasannya.
        elif a.cmd == "one":
            print(format_decision(diagnose(_record(a), temp_limit=a.temp_limit)))
        # Mode session: buka kasus lalu proses feedback satu per satu.
        else:
            # Buka kasus dengan parameter dari CLI (hasil diagnosis awal).
            case = open_case(_record(a), temp_limit=a.temp_limit,
                             max_attempt=a.max_attempt, max_rounds=a.max_rounds)
            # Cetak diagnosis awal.
            print(format_decision(case.decision))
            # Untuk setiap feedback yang diberikan (urut sesuai penulisan).
            for fb in a.feedback:
                # Wadah pembacaan baru.
                readings = {}
                # Satu feedback bisa berisi beberapa pasangan dipisah koma, mis. link_led=1,ping_ok=0.
                for pair in fb.split(","):
                    # Pisahkan 'nama=nilai' pada tanda sama dengan pertama.
                    key, _, val = pair.partition("=")
                    readings[key.strip()] = parse_value(val)
                # Tampilkan feedback yang sedang diproses.
                print(f"\n>> feedback petugas: {readings}")
                # Proses feedback: diagnosis ulang lalu perbarui state kasus.
                monitor_feedback(case, readings)
                # Cetak hasil diagnosis setelah feedback.
                print(format_decision(case.decision))
            # Setelah semua feedback: tampilkan state akhir, saran terakhir, dan hitungan gagal.
            print(f"\nSTATE AKHIR : {case.state}  (saran terakhir: {case.action}, "
                  f"attempt_count={case.attempt_count})")
            # Tampilkan riwayat perpindahan state (audit log).
            print("AUDIT LOG   :")
            # Cetak tiap baris riwayat dengan indentasi.
            for line in case.audit_log:
                print("  " + line)
    # Jika terjadi ValueError (nilai parameter salah/kolom CSV hilang) atau OSError (file tidak ditemukan).
    except (ValueError, OSError) as exc:
        # Cetak pesan error ke stderr (saluran error), bukan ke output biasa.
        print(f"ERROR: {exc}", file=sys.stderr)
        # Kode keluar 2 = ada error.
        return 2
    # Kode keluar 0 = sukses.
    return 0


# Blok ini hanya jalan jika file dieksekusi langsung (python -m device_help.cli), bukan saat diimpor.
if __name__ == "__main__":
    # Jalankan main() lalu keluar dengan kode hasilnya.
    raise SystemExit(main())
