# Panduan Demo, Live Challenge, dan Oral Defense (±15 menit)

Semua anggota harus bisa menjelaskan **seluruh** sistem. Latihan: setiap orang menjalankan perintah di bawah sendiri.

## A. Alur 15 menit
1. **Presentasi masalah (±2 mnt).** Pengguna: petugas helpdesk lab. Masalah: urutan cek tidak jelas, risiko perangkat overheat tetap dipakai, risiko privasi kredensial. PEAS ringkas (laporan P14 bagian 2). Tujuan/constraint: keselamatan dulu, hanya rekomendasi, tanpa meminta password. Alasan metode: aturan eksplisit, data kecil, harus bisa dijelaskan dan diaudit; RL tidak aman (coba-coba pada perangkat 85 °C), tidak ada data berlabel untuk ML.
2. **Demo normal (±3 mnt).** Buka terminal dari folder bersih: `python run_demo.py` → tunjukkan D1–D6, trace D3 (R3 COCOK), tabel vs expected 6/6. Lalu `python -m unittest discover -s tests -v` → satu test PASS (mis. T6).
3. **Live challenge (±4 mnt).** Lihat bagian B. Urutan: **tetapkan expected dulu (ucapkan keras)** → jalankan → bandingkan actual → analisis. Jangan mengubah expected agar PASS.
4. **Oral defense (±6 mnt).** Lihat bagian C.

## B. Playbook live challenge (perintah siap pakai)
| Penguji meminta | Jalankan | Expected |
|---|---|---|
| Ubah satu parameter (suhu) | `python -m device_help.cli one --temp_c 78 --sensor_ok 1 --power_led 1 --link_led 1 --ping_ok 1 --auth_ok 1` lalu ulangi dengan `--temp-limit 75` | READY, lalu STOP_ESCALATE |
| Boundary suhu tepat 80 | `... --temp_c 80 ...` | STOP_ESCALATE (≥ 80) |
| Data tidak tersedia (sensor None) | `... --sensor_ok None ...` atau tidak mengisi argumen | VERIFY_STOP |
| Tutup satu fasilitas (mis. ping tak terbaca) | `... --ping_ok None ...` pada suhu aman | VERIFY_STOP (data tak lengkap, tidak ditebak) |
| Feedback gagal (D3 tetap link_led=0) | `python -m device_help.cli session --id D3 --sensor_ok 1 --temp_c 39 --power_led 1 --link_led 0 --ping_ok 0 --auth_ok 0 --feedback link_led=0` | CHECK_CABLE → FOLLOW_UP → ESCALATE_TECH, tidak pernah READY |
| Ubah batas percobaan jadi 2/3 | tambah `--max-attempt 2` dan dua kali `--feedback link_led=0` | FOLLOW_UP lalu ESCALATE_TECH |
| Konflik prioritas | `--temp_c 85 --power_led 0 --link_led 0 --ping_ok 0 --auth_ok 0 --sensor_ok 1` | STOP_ESCALATE (bukan CHECK_POWER) |
| Dataset baru | edit/siapkan CSV berkolom sama → `python -m device_help.cli csv file.csv` | sesuai aturan |

**Jika tidak ada solusi legal** (mis. suhu 85): jelaskan bahwa sistem *sengaja berhenti* (STOP_ESCALATE) dan meneruskan ke teknisi, bukan memaksa saran.

## C. Kemungkinan pertanyaan lisan & pegangan jawaban
1. **Mengapa bukan sekadar `if` per ID?** Keputusan dihitung dari *fakta*, bukan ID. Tes T29: ID diganti/di-acak → keputusan sama; `engine.py` tidak memuat literal "D1".."D6". Aturan berupa data (`RULES`) berprioritas, sehingga bisa ditelusuri dan diubah tanpa mengubah alur.
2. **State awal, aksi valid, aksi ditolak?** State awal: record UNVERIFIED, attempt_count=0. Aksi valid: CHECK_CABLE untuk D3 (power=1, link=0). Aksi ditolak: DIAG_NETWORK untuk D3, karena preconditionnya link_led=1 tidak terpenuhi (R4 tidak cocok pada trace).
3. **Buktikan satu output dari fakta dan aturan.** D6: temp_c=85 ≥ 80 → R1b-temp COCOK → STOP_ESCALATE; R2–R6 tidak dievaluasi karena rantai berhenti (lihat `evidence/01`).
4. **Sensor tidak terbaca / ACK tapi feedback gagal?** Sensor None → R1a-kritis → VERIFY_STOP (FI-4). Feedback gagal: rekomendasi yang sama bertahan → attempt_count+1 → FOLLOW_UP → ESCALATE_TECH saat ≥ MAX_ATTEMPT (FI-1/FI-2); tidak pernah READY.
5. **Mengapa tidak semua permintaan dipaksakan menghasilkan layanan?** Data buruk atau kondisi berbahaya tidak boleh ditebak; menyarankan "cek kabel" pada perangkat 85 °C bisa merusak alat atau membahayakan orang. Berhenti dan eskalasi adalah hasil yang sah.
6. **Satu risiko + bukti kontrol?** Privasi: sistem tak punya fitur meminta/menyimpan kredensial; T5 & T30. Atau keselamatan: T6, T13, T16–T18 (`RISK_REGISTER.md`).
7. **Satu bug/counterexample dan uji ulang?** T16: suhu 85 + `power_led=None` pada v1 → VERIFY_STOP (salah). Akar masalah: R1a memvalidasi semua field sebelum keselamatan. Revisi: pisahkan R1a menjadi kritis/indikator dan taruh bahaya pasti di depan. Regresi: T16–T19, T9, T13 (`evidence/05`). Tambahan: mutation test 6/6 terbunuh.
8. **Dari mana angka/dataset & bagian mana dibantu AI?** `README.md` (Asal data) dan `AI_USAGE_LOG.md`. Jujur sebutkan bagian yang dibantu AI dan kamu sendiri memahami kodenya.

Pertanyaan tentang pengujian/etika/keterbatasan yang mungkin: kenapa suhu tepat 80 dianggap bahaya (kebijakan keselamatan konservatif); apa limitasi T27 (sensor_ok tidak diketahui + suhu 95 → VERIFY_STOP, bukan STOP_ESCALATE); mengapa MAX_ATTEMPT=1 (asumsi P14, dapat diubah, risiko over-eskalasi); mengapa READY bukan bukti perbaikan fisik.

## D. Peta kode (untuk menjawab "tunjukkan di kode")
- Validasi: `validate_record`, `_check_binary`, `_check_temp`
- Basis aturan: `RULES` (urutan prioritas 10, 20, 30, 40, 50 … 90)
- Inti keputusan: `diagnose(record)` → loop aturan sesuai prioritas, aturan pertama yang cocok menembak
- Explanation: `format_decision(decision)` dan `decision.trace`
- State & feedback: `open_case`, `monitor_feedback`, `Case.audit_log`
