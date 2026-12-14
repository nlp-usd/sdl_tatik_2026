# Catatan Kontribusi K08 (P15)

Pembagian modul mengikuti **rencana kerja P14 FINAL**. Fungsi kelompok dirotasi sesuai **Modul 15**: A memimpin tes, B integrasi kode, C penjelasan dan dampak. Rotasi ini dibuat supaya tiap anggota memegang fungsi yang berbeda dari perannya di P14. Setiap anggota tetap meninjau semua komponen dan siap mendemokan bagian mana pun.

| Anggota | Peran P14 | Modul P15 (rencana P14) | Fungsi rotasi Modul 15 | File/fungsi | Jawaban live challenge |
|---|---|---|---|---|---|
| Benedictus Farrel Ehud Santoso (255314117) | Masalah, PEAS, metrik/baseline, proposal akhir, log AI | Stub intent dan KB respons | **A – memimpin tes** | `stub_intent.py`, `KB` di `campus_desk.py`, menjalankan dan merekap `evidence/02`, `evidence/06` | Masalah dan metrik |
| Bartolomeus Simanjuntak (255314091) | State, aksi/aturan, metode, trace manual | Rule engine dan audit log | **B – integrasi kode** | `campus_desk.py` (`validate_message`, `RULES`, `decide`, `update_state`, audit), `run_all.py`, `demo_uas.py` | Urutan aturan |
| Satya Rey Imanuel Takahepis (255314078) | Rencana tes, risk register, matriks keterlacakan | Unit test 6 kategori dan failure injection (M4) | **C – penjelasan dan dampak** | `test_cases.py`, `test_campus_desk.py`, `evaluasi.py`, `baselines.py`, `RISK_REGISTER.md`, `SYSTEM_CARD.md`, `REVISI.md` | Risiko |

## Log perubahan
| Tanggal | Oleh | Perubahan |
|---|---|---|
| (P14) | Kelompok | Dokumen P14 FINAL: state, aturan C1–R8, trace M1–M6, tes 1–11, risk register 1–7 |
| 13-12-2026 | Kelompok, dibantu AI | Prototipe disesuaikan dengan P14 FINAL: nama intent, urutan C1 → G1 → C2 → R8, H7, data M1–M6, tes 1–11 |
| 13-12-2026 | Kelompok, dibantu AI | Revisi v1 → v2 (NaN, bool, koma desimal) dan mutation test; stub intent dan uji ragam kalimat (risiko 7) |
| 13-12-2026 | Kelompok, dibantu AI | Laporan P15, laporan final UAS, cheat sheet, slide, dan ZIP dibangun ulang dari hasil eksekusi |
| | | *(tambahkan baris setiap ada perubahan berikutnya, dengan nama anggota yang mengerjakan)* |

## Kesiapan demo (centang setelah benar-benar latihan)
| Bagian | Benedictus | Bartolomeus | Satya |
|---|---|---|---|
| Demo normal `python demo_uas.py` | ☐ | ☐ | ☐ |
| Menjelaskan trace satu pesan (M3 / M5) | ☐ | ☐ | ☐ |
| Failure injection M4 (balasan klarifikasi) | ☐ | ☐ | ☐ |
| Live challenge dengan `--expected` | ☐ | ☐ | ☐ |
| Revisi v1 → v2 dan mutation test | ☐ | ☐ | ☐ |
| Risiko, etika, keterbatasan | ☐ | ☐ | ☐ |
