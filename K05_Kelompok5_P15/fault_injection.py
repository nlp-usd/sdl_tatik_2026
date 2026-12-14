"""Fault injection & recovery (Modul 15 soal 6): state sebelum -> event -> tindakan/plan baru
-> feedback -> state sesudah. Semua feedback adalah SIMULASI laporan petugas, bukan tindakan fisik."""
# ==================== RINGKASAN FILE ====================
# fault_injection.py mensimulasikan GANGGUAN (fault injection) dan PEMULIHAN (recovery).
# Idea: mulai dari kasus perangkat D3 (kabel bermasalah), lalu suntikkan 'event' (laporan petugas
# yang bermacam-macam) untuk melihat bagaimana state kasus berubah:
#   FI-1 : saran gagal sekali -> langsung eskalasi
#   FI-2 : batas percobaan diubah jadi 2
#   FI-3 : kabel pulih tetapi muncul masalah berikutnya (jaringan)
#   FI-4 : sensor mendadak tidak terbaca -> berhenti
#   FI-5 : suhu mendadak naik -> berhenti
#   FI-6 : setelah berhenti karena bahaya, laporan 'suhu normal' tidak membuka kasus lagi
# Semua feedback hanyalah SIMULASI laporan petugas, bukan tindakan fisik. Jalankan: python fault_injection.py
import os
# sys: jalur impor dan encoding output.
import sys

# Pastikan package device_help bisa diimpor dari folder ini.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
# Pembaca CSV, pemroses feedback, dan pembuka kasus.
from device_help import load_records, monitor_feedback, open_case  # noqa: E402

# Folder skrip ini.
HERE = os.path.dirname(os.path.abspath(__file__))


# Mencetak satu baris ringkasan kondisi kasus: state, saran terakhir, hitungan gagal, jumlah putaran.
def show(case, title):
    # Format rapi memakai :<14 dan :<13 (lebar kolom tetap).
    print(f"  state={case.state:<14} saran terakhir={case.action:<13} attempt_count={case.attempt_count} "
          f"rounds={case.rounds}   <- {title}")


# Menjalankan satu skenario: membuka kasus, menyuntikkan daftar event, mencetak state sebelum dan sesudah.
# Parameter: name (judul), record (data awal), events (daftar pasangan deskripsi dan pembacaan baru), **kw (parameter kasus seperti max_attempt).
def scenario(name, record, events, **kw):
    # Garis pemisah antar skenario.
    print("=" * 100)
    # Cetak judul dan parameter yang dipakai.
    print(f"SKENARIO {name}   parameter: {kw or 'default (MAX_ATTEMPT=1)'}")
    # Buka kasus awal. **kw meneruskan parameter ekstra (mis. max_attempt=2).
    case = open_case(record, **kw)
    # Cetak kondisi SEBELUM ada gangguan.
    show(case, "SEBELUM (hasil diagnosis awal)")
    # Tampilkan data awal tanpa kolom id.
    print(f"  fakta awal: { {k: v for k, v in record.items() if k != 'id'} }")
    # Untuk setiap event yang disuntikkan.
    for desc, readings in events:
        # Deskripsi gangguan/laporan.
        print(f"\n  EVENT   : {desc}")
        # Pembacaan baru yang dilaporkan petugas.
        print(f"  FEEDBACK: pembacaan baru dari petugas = {readings}")
        # Terapkan event ke kasus.
        monitor_feedback(case, readings)
        # Cek baris riwayat terakhir: jika feedback diabaikan karena kasus sudah berhenti,
        if "diabaikan" in case.audit_log[-1]:
            # maka tidak ada diagnosis ulang.
            print("  KEPUTUSAN ulang: tidak dievaluasi (kasus sudah berhenti; butuh tindakan manusia)")
        # Jika tidak diabaikan, tampilkan hasil diagnosis ulang.
        else:
            # Aksi, aturan, dan alasan hasil diagnosis ulang.
            print(f"  KEPUTUSAN ulang: {case.decision.action} (aturan {case.decision.rule_id}) - "
                  f"{case.decision.reason}")
        # Cetak kondisi SESUDAH event.
        show(case, "SESUDAH")
    # Tampilkan riwayat lengkap perpindahan state.
    print("\n  AUDIT LOG:")
    # Cetak tiap baris riwayat.
    for line in case.audit_log:
        print("    " + line)
    # Cetak state akhir. Jika bukan READY, ditegaskan bahwa kasus tidak pernah dinyatakan siap.
    print(f"  HASIL AKHIR: {case.state}" + ("  (tidak pernah dinyatakan READY)" if case.state != "READY" else ""))
    # Baris kosong pemisah.
    print()
    # Kembalikan kasus (agar bisa dipakai lagi bila perlu).
    return case


# Menjalankan seluruh skenario FI-1 sampai FI-6.
def main():
    # Paksa output UTF-8.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    # Ambil data perangkat D3 dari CSV. next(...) mengambil elemen pertama yang cocok dengan syarat id sama dengan D3.
    d3 = next(r for r in load_records(os.path.join(HERE, "data", "K05_DEVICE_HELP.csv")) if r["id"] == "D3")

    # FI-1: kabel sudah dicek tetapi link_led tetap 0 -> dengan batas percobaan 1, langsung eskalasi ke teknisi.
    scenario("FI-1 (kartu kasus): D3 sesudah CHECK_CABLE, link_led tetap 0", d3,
             [("petugas sudah mengecek kabel/port, link_led masih 0", {"link_led": 0})])
    # FI-2: batas percobaan 2 -> gagal pertama FOLLOW_UP, gagal kedua baru eskalasi.
    scenario("FI-2: batas percobaan diubah jadi 2", d3,
             [("cek kabel pertama gagal", {"link_led": 0}),
              ("cek kabel kedua juga gagal", {"link_led": 0})], max_attempt=2)
    # FI-3 (pemulihan): kabel pulih, link_led=1, saran maju ke DIAG_NETWORK (ada kemajuan, hitungan gagal di-reset).
    scenario("FI-3 (pemulihan): kabel diganti, link hidup tetapi ping masih gagal", d3,
             [("kabel diganti, link_led=1", {"link_led": 1})], max_attempt=2)
    # FI-4: sensor_ok tiba-tiba None -> data kritis tidak valid -> berhenti (VERIFY_STOP).
    scenario("FI-4: sensor berhenti terbaca setelah saran diberikan", d3,
             [("sensor_ok menjadi None", {"sensor_ok": None})], max_attempt=2)
    # FI-5: suhu naik menjadi 85 -> bahaya baru mengalahkan saran lama -> STOP_ESCALATE.
    scenario("FI-5: suhu naik setelah saran diberikan", d3,
             [("temp_c naik menjadi 85", {"temp_c": 85})], max_attempt=2)
    # FI-6: data awal sudah berbahaya (suhu 85), lalu petugas melapor suhu 30 -> sistem TIDAK lanjut sendiri; tetap berhenti
    # sampai ada keputusan manusia. {**d3, 'temp_c': 85} = salinan d3 dengan suhu diganti.
    scenario("FI-6: setelah berhenti karena bahaya, petugas melapor suhu normal", {**d3, "temp_c": 85},
             [("temp_c dilaporkan 30", {"temp_c": 30})])


# Jalankan main() hanya bila file dieksekusi langsung.
if __name__ == "__main__":
    # Panggil fungsi utama.
    main()
