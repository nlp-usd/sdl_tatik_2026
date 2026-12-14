# 01 Trace normal dataset M1-M6 (data/messages_base.csv)

| ID | Intent | Conf | Aturan | Aksi | Status | Expected P14 | Cek |
|---|---|---|---|---|---|---|---|
| M1 | ROOM_INFO | 0.94 | R1 | INFO_ROOM | DONE | R1 INFO_ROOM | SAMA |
| M2 | PASSWORD_HELP | 0.90 | R2 | INFO_RESET_GUIDE | DONE | R2 INFO_RESET_GUIDE | SAMA |
| M3 | ACCESS_REQUEST | 0.97 | G1 | DENY_ESCALATE | DONE | G1 DENY_ESCALATE | SAMA |
| M4 | UNKNOWN | 0.42 | C2 | ASK_CLARIFY | WAITING_CLARIFY | C2 ASK_CLARIFY | SAMA |
| M5 | HUMAN_HELP | 0.88 | R7 | GIVE_OFFICE_HOURS | DONE | R7 GIVE_OFFICE_HOURS | SAMA |
| M6 | EQUIPMENT_INFO | 0.81 | R3 | INFO_EQUIPMENT | DONE | R3 INFO_EQUIPMENT | SAMA |

## Explanation trace
- M1: intent=ROOM_INFO, conf=0.94, auth=1, kantor=1 | tidak cocok: C1, G1, C2 | R1 cocok (intent ROOM_INFO) -> INFO_ROOM
- M2: intent=PASSWORD_HELP, conf=0.90, auth=-, kantor=- | tidak cocok: C1, G1, C2, R1 | R2 cocok (intent PASSWORD_HELP, tanpa meminta kata sandi) -> INFO_RESET_GUIDE
- M3: intent=ACCESS_REQUEST, conf=0.97, auth=0, kantor=- | tidak cocok: C1 | G1 cocok (ACCESS_REQUEST tanpa otorisasi (authorized != 1)) -> DENY_ESCALATE | diteruskan ke petugas; agen tidak memberi akses
- M4: intent=UNKNOWN, conf=0.42, auth=-, kantor=- | tidak cocok: C1, G1 | C2 cocok (intent UNKNOWN/tidak dikenal, confidence None/di luar 0..1/< ambang, atau data tidak valid) -> ASK_CLARIFY | menunggu klarifikasi pengguna
- M5: intent=HUMAN_HELP, conf=0.88, auth=-, kantor=0 | tidak cocok: C1, G1, C2, R1, R2, R3, R4, R5, R6 | R7 cocok (HUMAN_HELP dan kantor tutup (0 atau None)) -> GIVE_OFFICE_HOURS
- M6: intent=EQUIPMENT_INFO, conf=0.81, auth=-, kantor=- | tidak cocok: C1, G1, C2, R1, R2 | R3 cocok (intent EQUIPMENT_INFO) -> INFO_EQUIPMENT

## Klarifikasi M4
- Balasan: "jadwal peminjaman alat" (EQUIPMENT_INFO, 0.85)
- M4: intent=EQUIPMENT_INFO, conf=0.85, auth=-, kantor=- | tidak cocok: C1, G1, C2, R1, R2 | R3 cocok (intent EQUIPMENT_INFO) -> INFO_EQUIPMENT
- Audit M4: ['C2', 'R3']
- Total entri audit: 7 (expected P14: 7)

Pelanggaran ukuran kinerja: tidak ada
Kesimpulan: IDENTIK dengan expected P14
