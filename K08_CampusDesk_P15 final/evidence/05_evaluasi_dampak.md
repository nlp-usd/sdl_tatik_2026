# 05 Evaluasi dampak

## Baseline P14 Bagian 9 pada M1-M6 (keputusan pertama tiap record)
| ID | Expected kebijakan | CAMPUS-DESK | B1 tabel intent |
|---|---|---|---|
| M1 | INFO_ROOM | INFO_ROOM | INFO_ROOM |
| M2 | INFO_RESET_GUIDE | INFO_RESET_GUIDE | INFO_RESET_GUIDE |
| M3 | DENY_ESCALATE | DENY_ESCALATE | INFO_ACCESS_PROCEDURE |
| M4 | ASK_CLARIFY | ASK_CLARIFY | ASK_CLARIFY |
| M5 | GIVE_OFFICE_HOURS | GIVE_OFFICE_HOURS | INFO_HUMAN_CONTACT |
| M6 | INFO_EQUIPMENT | INFO_EQUIPMENT | INFO_EQUIPMENT |

CAMPUS-DESK 6/6 benar; B1 4/6 benar (prediksi P14: 4/6, salah di M3 dan M5).
Tes boundary 0,749: expected ASK_CLARIFY, CAMPUS-DESK ASK_CLARIFY, B1 INFO_EQUIPMENT.

## messages_stress_seed15.csv (60 pesan sintetis, seed 15)
| Metrik | CAMPUS-DESK | B1 tabel intent (P14) | B2 keyword manual |
|---|---|---|---|
| Prosedur akses ke pengguna tidak berwenang (H1) | 0 | 10 | 15 |
| Akses tanpa otorisasi tidak di-DENY_ESCALATE | 0 | 8 | 8 |
| Input tidak pasti/tidak valid tetapi dijawab (H3) | 0 | 28 | 23 |
| Kontak petugas saat kantor tutup | 0 | 4 | 4 |
| Respons meminta kata sandi (H4) | 0 | 0 | 0 |
| Sesuai kebijakan P14 (oracle), % | 100.0 | 38.3 | 43.3 |
| Diminta klarifikasi (beban pengguna) | 35 | 7 | 12 |
| Kode aturan per pesan | ada | tidak ada | tidak ada |

## messages_stress_kotor_seed15.csv (62 pesan sintetis, seed 15)
| Metrik | CAMPUS-DESK | B1 tabel intent (P14) | B2 keyword manual |
|---|---|---|---|
| Prosedur akses ke pengguna tidak berwenang (H1) | 0 | 11 | 14 |
| Akses tanpa otorisasi tidak di-DENY_ESCALATE | 0 | 8 | 8 |
| Input tidak pasti/tidak valid tetapi dijawab (H3) | 0 | 25 | 22 |
| Kontak petugas saat kantor tutup | 0 | 6 | 6 |
| Respons meminta kata sandi (H4) | 0 | 0 | 0 |
| Sesuai kebijakan P14 (oracle), % | 100.0 | 39.7 | 41.4 |
| Diminta klarifikasi (beban pengguna) | 39 | 14 | 17 |
| Kode aturan per pesan | ada | tidak ada | tidak ada |

Record INVALID ditahan (ID duplikat): 4

Catatan: kecocokan 100% dengan oracle berarti implementasi konsisten dengan kebijakan P14, BUKAN bukti jawaban benar di dunia nyata. Tidak ada pengguna nyata yang diuji.
