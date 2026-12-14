# Catatan Revisi P15 — DEVICE-HELP (K05), Kelompok 5

Dokumen ini memenuhi Modul 15 soal 7 (revisi berbasis bukti) dan menandai bagian desain P14 yang berubah.
Bukti mentah: `evidence/05_revisi_sebelum_sesudah.md`, `evidence/06_mutation_test.md`, `evidence/03_tabel_tes_actual.md`.

## 1. Kelemahan yang ditemukan
Versi pertama implementasi mengikuti **persis urutan aturan P14**: satu aturan validasi `R1a` (semua field wajib harus valid) berada di depan seluruh aturan keselamatan `R1b`. Counterexample dirancang lewat analisis desain, dengan **expected ditetapkan sebelum program dijalankan** berdasarkan prinsip "bahaya yang sudah pasti tidak boleh diturunkan menjadi sekadar permintaan verifikasi data".

## 2. Hasil sebelum revisi
Dari 39 tes, 36 PASS dan 3 FAIL:

| Tes | Input (sensor, suhu, power, link, ping, auth) | Expected | Actual v1 | Hasil |
|---|---|---|---|---|
| T16 | 1, 85, None, 1, 1, 1 | STOP_ESCALATE | VERIFY_STOP | FAIL |
| T17 | 0, None, 1, 1, 1, 1 | STOP_ESCALATE | VERIFY_STOP | FAIL |
| T18 | 0, 40, 1, 1, None, 1 | STOP_ESCALATE | VERIFY_STOP | FAIL |

Trace T16 (v1): aturan `R1a` langsung COCOK karena `power_led=None`; aturan suhu tidak pernah dievaluasi.

## 3. Akar penyebab
`R1a` menolak data bila **field mana pun** bermasalah, padahal keselamatan hanya bergantung pada `sensor_ok` dan `temp_c`. Satu indikator rusak yang tidak relevan (`power_led`, `ping_ok`) menutupi bahaya yang sudah pasti (suhu 85 °C, atau sensor yang jelas rusak). Dampak bagi pengguna: petugas hanya diminta "verifikasi data" dan tidak diarahkan mengeskalasi ke teknisi. Ini kelemahan **desain**, bukan kesalahan ketik.

## 4. Perubahan
| Sebelum (P14) | Sesudah (P15) |
|---|---|
| R1a (10): ada field apa pun invalid → VERIFY_STOP | **R1b-sensor (10)**: sensor_ok = 0 (valid) → STOP_ESCALATE |
| R1b-sensor (20): sensor_ok = 0 → STOP_ESCALATE | **R1a-kritis (20)**: sensor_ok atau temp_c invalid → VERIFY_STOP |
| R1b-temp (30): temp_c ≥ 80 → STOP_ESCALATE | **R1b-temp (30)**: temp_c valid dan ≥ batas → STOP_ESCALATE |
| (tidak ada) | **R1a-indikator (40)**: power/link/ping/auth invalid → VERIFY_STOP |
| R2–R6 | R2–R6 tidak berubah |

Tambahan: bila keputusan `STOP_ESCALATE` diambil sementara ada field lain yang bermasalah, trace mencatatnya sebagai catatan ("data lain juga bermasalah ... verifikasi setelah ditangani teknisi").

## 5. Tes regresi sesudah revisi
- T16–T18: FAIL → **PASS**.
- Regresi yang sengaja dijaga: T9 (sensor_ok=2 tetap VERIFY_STOP), T13 (konflik suhu vs daya tetap STOP_ESCALATE), T19 (indikator None pada suhu aman tetap VERIFY_STOP), D1–D6 tetap 6/6 sesuai P14.
- Seluruh suite: **39/39 PASS**; dataset sintetis 15/15.
- Mutation test terpisah (bug disuntik ke salinan sementara, kode asli tidak diubah): **6/6 mutan terbunuh**.

## 6. Temuan kecil lain pada prototipe awal (diperbaiki)
- Penomoran audit log melompat (0 → 2) karena memakai `panjang+1`; terlihat saat meninjau keluaran fault injection; diperbaiki.
- File CSV yang tidak ada menghasilkan traceback mentah di CLI; diganti pesan error yang jelas.
- Batas total putaran feedback `MAX_ROUNDS` (default 5) **ditambahkan sebagai kontrol baru** untuk risiko K3 (saran berulang tanpa batas), bukan hasil tes yang gagal; diuji oleh T37.

## 7. Dampak pada dokumen P14 (tidak perlu ditulis ulang seluruhnya)
| Bagian P14 | Perubahan |
|---|---|
| Aturan/policy (R1a–R6) | R1a dipecah menjadi R1a-kritis dan R1a-indikator; urutan prioritas baru (tabel di atas) |
| Hand trace / worked example D1–D6 | **Tidak berubah** (hasil D1–D6 tetap sama) |
| Rencana tes (bagian 7) | T1–T14 dipertahankan; ditambah T15–T39 |
| State & feedback (bagian 3B) | Tidak berubah; ditambah batas `MAX_ROUNDS` |
| Risk register | K1–K5 diperbarui dengan bukti; **K6** (bahaya tertutup field tak relevan) dan **K7** (READY dibaca sebagai perbaikan fisik) ditambahkan |
| Parameter | Tidak berubah: batas suhu 80 °C, `MAX_ATTEMPT` = 1 |

## 8. Batas klaim
Revisi diuji hanya pada data sintetis dan simulasi feedback. Limitasi yang tetap ada dan tercatat: kombinasi `sensor_ok` tidak diketahui + suhu tinggi (T27) menghasilkan VERIFY_STOP, bukan STOP_ESCALATE.
