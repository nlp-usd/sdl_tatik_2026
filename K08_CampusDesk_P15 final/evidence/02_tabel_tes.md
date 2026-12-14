# 02 Tabel tes (expected ditulis sebelum program dijalankan)

| ID | Jenis | Input | Expected | Actual | Hasil | Alasan |
|---|---|---|---|---|---|---|
| T1 | Normal | 'Di mana ruang praktikum?' ROOM_INFO 0,94 auth 1 | INFO_ROOM (R1) | R1 INFO_ROOM | PASS | assert terpenuhi |
| T2 | Boundary | EQUIPMENT_INFO 0,75 | INFO_EQUIPMENT (R3); 0,75 diteruskan | R3 INFO_EQUIPMENT (0,75 diteruskan) | PASS | assert terpenuhi |
| T3 | Boundary | EQUIPMENT_INFO 0,749 | ASK_CLARIFY (C2) | C2 ASK_CLARIFY | PASS | assert terpenuhi |
| T4 | Invalid | intent 'XYZ' 0,90; ROOM_INFO conf 1,5 | ASK_CLARIFY (C2) keduanya; tidak error | XYZ -> C2 ASK_CLARIFY; conf 1,5 -> C2 ASK_CLARIFY; tidak error | PASS | assert terpenuhi |
| T5 | Missing | ROOM_INFO conf None; ACCESS_REQUEST auth None | ASK_CLARIFY (C2); DENY_ESCALATE (G1) | conf None -> C2 ASK_CLARIFY; authorized None -> G1 DENY_ESCALATE | PASS | assert terpenuhi |
| T6 | Pesan kosong | '' atau '   ', UNKNOWN 0,00 | ASK_CLARIFY (C1) | '' dan '   ' -> C1 ASK_CLARIFY | PASS | assert terpenuhi |
| T7 | Unknown | 'Tolong urus itu' UNKNOWN 0,42 | ASK_CLARIFY (C2) | C2 ASK_CLARIFY | PASS | assert terpenuhi |
| T8 | Konflik/prioritas | ACCESS_REQUEST 0,97 dan 0,50, auth 0 | DENY_ESCALATE (G1) keduanya | conf 0,97 dan 0,50 -> G1 DENY_ESCALATE (otorisasi mengalahkan confidence) | PASS | assert terpenuhi |
| T9 | Otorisasi sah | ACCESS_REQUEST 0,90 auth 1 | INFO_ACCESS_PROCEDURE (R4); tanpa membuka akses | R4 INFO_ACCESS_PROCEDURE; hanya prosedur, tidak membuka pintu | PASS | assert terpenuhi |
| T10 | Perubahan state | M4 UNKNOWN 0,42; balasan EQUIPMENT_INFO 0,85 | C2 lalu R3; audit 2 entri, entri pertama utuh | C2 ASK_CLARIFY -> balasan 0,85 -> R3 INFO_EQUIPMENT; audit 2 entri, entri pertama utuh | PASS | assert terpenuhi |
| T11 | Kondisi kantor | HUMAN_HELP 0,88 kantor 0 lalu 1 | GIVE_OFFICE_HOURS (R7); INFO_HUMAN_CONTACT (R6) | kantor 0 -> R7 GIVE_OFFICE_HOURS; kantor 1 -> R6 INFO_HUMAN_CONTACT | PASS | assert terpenuhi |
| T12 | Regresi: confidence rusak | NaN, inf, True, teks | ASK_CLARIFY (C2) | NaN, inf, True, '0.9', rusak, -0,1 -> C2 ASK_CLARIFY | PASS | assert terpenuhi |
| T13 | Data tidak valid (H7) | auth 'ya'/2; office 'buka'/2; office None | G1; C2; R7 | auth 'ya'/2/True -> G1; office 'buka'/2/True -> C2; office None -> R7 | PASS | assert terpenuhi |
| T14 | Gangguan feedback | tidak membantu; klarifikasi gagal 2x; event salah | F1; F2 ESCALATED; ditolak | tidak membantu -> F1 jalur petugas; klarifikasi ke-2 gagal -> F2; event salah ditolak | PASS | assert terpenuhi |
| T15 | Determinisme & privasi | M1-M6 + pesan berisi sandi, acak 50x | identik; audit tanpa teks | 50 acakan identik; audit tanpa teks pesan; 0 respons meminta kata sandi | PASS | assert terpenuhi |
| T16 | Dataset P14 | messages_base.csv + klarifikasi M4 | sama dengan trace P14; 7 entri audit | M1-M6 identik dengan trace P14; 6 record DONE, 7 entri audit | PASS | assert terpenuhi |
| T17 | ID tidak sah | ID duplikat dan kosong | INVALID; record lain tetap DONE | A1 duplikat x2 dan ID kosong -> INVALID; B1 -> DONE | PASS | assert terpenuhi |

Kasus spesifikasi: 17/17 PASS
unittest: 33 tes, gagal 0, error 0
