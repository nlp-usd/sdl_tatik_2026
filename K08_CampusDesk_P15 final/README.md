# K08 – CAMPUS-DESK (P15 & UAS Sistem Cerdas E)

Prototipe agen informasi kampus dengan interpretasi intent dan otorisasi berbasis aturan.
Implementasi langsung dokumen **P14 FINAL K08 CAMPUS-DESK**: state, aturan C1 → G1 → C2 → R1–R8, trace M1–M6, tes 1–11, risk register 1–7, dan metrik serta baseline Bagian 9.

**Kelompok K08**: Benedictus Farrel Ehud Santoso (255314117), Bartolomeus Simanjuntak (255314091),
Satya Rey Imanuel Takahepis (255314078). Program Studi Informatika, Universitas Sanata Dharma, 2026.

## Lingkungan
- Python 3.14.7 (diuji di Windows 11). Python 3.9 ke atas seharusnya cukup.
- **Hanya pustaka standar** (csv, math, random, re, unittest, copy, json). Tidak perlu `pip install`.
- Notebook opsional: `P15_CAMPUS_DESK.ipynb` (butuh Jupyter bila ingin dibuka).
- Seed data sintetis: **15**. Semua data sintetis, tanpa data pribadi nyata.

## Cara menjalankan (dari kernel/terminal bersih, di folder ini)
```
python demo_uas.py                 # demo normal M1–M6 + explanation trace + tes T1
python demo_uas.py tes             # 17 kasus (T1–T11 dari P14 + T12–T17) + 33 unittest
python run_all.py                  # tulis seluruh evidence ke evidence/ (exit 0 = semua OK)
python -m unittest test_campus_desk
python revisi/revisi_dan_mutasi.py # bukti revisi v1 -> v2 dan mutation test
```
Notebook: buka `P15_CAMPUS_DESK.ipynb`, lalu **Kernel → Restart & Run All**.

## Struktur
| File | Isi |
|---|---|
| `campus_desk.py` | Rule engine dan audit: `load_messages_csv`, `validate_message`, `validate_batch`, `RULES`, `decide_one`/`decide`, `explain`, `check_invariants`, `new_state`, `run_queue`, `update_state`, `monitor_feedback`, KB respons |
| `stub_intent.py` | Intent classifier stub (kata kunci, deterministik) + ragam kalimat baku/informal untuk risiko 7 |
| `test_cases.py` | T1–T11 = rencana pengujian P14 FINAL Bagian 7; T12–T17 tambahan P15 |
| `test_campus_desk.py` | 33 unittest (spesifikasi, CSV, 1.440 kombinasi, anti-hardcode ID, state, stub, demo) |
| `baselines.py` | B1 = baseline P14 Bagian 9 (tabel intent → respons), B2 keyword manual |
| `evaluasi.py` | Generator data sintetis seed 15, oracle kebijakan P14, metrik, baseline M1–M6, uji ragam kalimat |
| `revisi/revisi_dan_mutasi.py` | Counterexample implementasi v1 vs v2, mutation test |
| `run_all.py` | Menulis `evidence/00`–`06` |
| `demo_uas.py` | Skrip demo dan live challenge UAS |
| `data/` | `messages_base.csv` (M1–M6 dari P14 FINAL), `expected_p14.json`, data stress bersih dan kotor (seed 15) |
| `evidence/` | Ringkasan run, trace, tabel tes, gangguan, revisi, evaluasi, ragam kalimat |
| `SYSTEM_CARD.md`, `RISK_REGISTER.md`, `REVISI.md`, `KONTRIBUSI.md`, `LOG_AI_DAN_SUMBER.md` | Dokumentasi |
| `LAPORAN_P15.pdf`, `LAPORAN_FINAL_UAS.pdf`, `CHEATSHEET_UAS.pdf` | Laporan dan bahan presentasi (`python buat_laporan.py` membangun ulang) |
| `TEMPLATE_REFLEKSI_INDIVIDU.md` | Kerangka refleksi 150–200 kata (diisi masing-masing anggota) |

## Input dan output
- **Input** (`data/messages_base.csv`): `msg_id, text, intent, confidence, authorized, office_open`.
  Confidence boleh `0.94` atau `0,94`. Sel kosong dibaca `None` (A5), nilai rusak ditandai `InvalidValue` (tidak ditebak).
- **Output** per pesan: status (`DONE`, `WAITING_CLARIFY`, `ESCALATED`, `INVALID`), kode aturan, aksi, teks respons KB sintetis, dan explanation trace.
  Audit log append-only menyimpan kode dan aksi **tanpa teks pesan**.

## Aturan (P14 FINAL; dicek berurutan, aturan pertama yang cocok dipakai)
C1 pesan kosong/None/spasi → ASK_CLARIFY ·
G1 ACCESS_REQUEST dan authorized ≠ 1 (0, None, tidak valid) → DENY_ESCALATE ·
C2 intent UNKNOWN/tidak dikenal, confidence None/di luar 0–1/< 0,75, atau data tidak valid (H7) → ASK_CLARIFY ·
R1 ROOM_INFO → INFO_ROOM · R2 PASSWORD_HELP → INFO_RESET_GUIDE · R3 EQUIPMENT_INFO → INFO_EQUIPMENT ·
R4 ACCESS_REQUEST dan authorized = 1 → INFO_ACCESS_PROCEDURE · R5 OFFICE_HOURS → GIVE_OFFICE_HOURS ·
R6 HUMAN_HELP dan kantor = 1 → INFO_HUMAN_CONTACT · R7 HUMAN_HELP dan kantor 0/None → GIVE_OFFICE_HOURS · R8 pengaman → ASK_CLARIFY.

Tambahan P15 (dari kontrol risiko P14):
- F1: feedback tidak membantu → jalur petugas (ESCALATED). Bentuknya INFO_HUMAN_CONTACT bila kantor buka, GIVE_OFFICE_HOURS bila tutup.
- F2: klarifikasi ke-2 masih tidak jelas → jalur petugas. Ini batas percobaan klarifikasi dari risiko 6.
- V0: ID kosong/duplikat → INVALID, tidak diberi respons, dicatat untuk petugas.

## Sumber data
- M1–M6, klarifikasi M4 (EQUIPMENT_INFO 0,85), dan expected: dokumen P14 FINAL K08 Bagian 6 (Trace).
- T1–T11: dokumen P14 FINAL Bagian 7. T12–T17: tambahan P15.
- Data stress: `evaluasi.make_stress(seed=15)`; isi KB dan jam kantor adalah **data sintetis**.

## Slide presentasi
16 slide di Claude (artifact "Presentasi UAS CAMPUS-DESK K08"); unduh PDF/PPTX lewat menu Share › Export.
