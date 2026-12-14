# Catatan Kontribusi Tiga Anggota — Kelompok 5 (K05 DEVICE-HELP)

> **Template: isi sendiri sesuai kenyataan.** Aturan UAS: setiap anggota harus siap menjelaskan dan mendemokan bagian mana pun,
> jadi tabel ini hanya pembagian kerja, bukan batas pengetahuan. Jangan mengklaim kontribusi yang tidak benar-benar dikerjakan.

| Anggota                           | NIM       | Peran P15 (rotasi)  | Fungsi/berkas yang ditangani                             | Tes yang ditangani | Dokumen                                    |
| --------------------------------- | --------- | ------------------- | -------------------------------------------------------- | ------------------ | ------------------------------------------ |
| Benediktus Andito Wahyu Bagaskara | 255314068 | pemimpin tes        | cases.py, test_engine.py, run_tests.py, mutation_test.py | T1–T14, T31–T37    | Risk register K3 dan K6; refleksi pribadi  |
| Yohanes Dheni Prasetyo            | 255314142 | integrasi kode      | engine.py (validasi, RULES, diagnose), loader.py, cli.py | T6–T13, T16–T27    | Risk register K1 dan K2; catatan revisi    |
| Gilbert Gaffin Pramudya           | 255314086 | penjelasan & dampak | format_decision, README, system card, risk register      | T5, T28–T30        | Risk register K4, K5, dan K7; AI usage log |

Usulan pembagian, mengikuti PJ risiko di P14:

- **Benediktus Andito Wahyu Bagaskara (memimpin tes):** `cases.py`, `run_tests.py`, `mutation_test.py`, risiko K3 & K6; T1–T14, T31–T37.
- **Yohanes Dheni Prasetyo (integrasi kode):** `engine.py` (validasi, RULES, diagnose), `loader.py`, `cli.py`, risiko K1–K2; T6–T13, T16–T27.
- **Gilbert Gaffin Pramudya (penjelasan & dampak):** `format_decision`, README, system card, risk register, risiko K4–K5, K7; T5, T28–T30.

## Log perubahan bersama (isi tanggal & siapa)

| Tanggal     | Perubahan                                                                   | Oleh    | Ditinjau oleh |
| ----------- | --------------------------------------------------------------------------- | ------- | ------------- |
| 11 Des 2026 | Implementasi engine v1 sesuai urutan aturan P14                             | Bersama | Bersama       |
| 11 Des 2026 | Temuan counterexample T16–T18 dan revisi R1a → R1a-kritis/R1b/R1a-indikator | Bersama | Bersama       |
| 11 Des 2026 | Mutation test & fault injection                                             | Bersama | Bersama       |
