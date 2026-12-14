# DEVICE-HELP (K05) — Rule-based troubleshooting perangkat laboratorium

UAS Sistem Cerdas (DAIS21W) · Kelompok 5 · Program Studi Informatika, Universitas Sanata Dharma · 2026

Prototipe sistem pakar berbasis aturan (**rule engine berprioritas + forward chaining + explanation trace**)
yang membantu helpdesk membaca status perangkat lab dan **merekomendasikan** langkah pemeriksaan.
Sistem tidak mengubah kredensial, tidak mereset akun, dan tidak mengendalikan perangkat. Keputusan akhir selalu di tangan petugas.

## Persyaratan
- Python 3.9 atau lebih baru (kode hanya memakai fitur pustaka standar; **diuji hanya pada Python 3.12.3**)
- **Tanpa dependensi eksternal** (hanya pustaka standar). Tidak butuh internet, GPU, database, atau data pribadi.
- Tidak ada unsur acak, sehingga tidak ada *seed*. Hasil selalu deterministik (dibuktikan tes T28).

## Cara menjalankan dari kondisi bersih
```bash
cd K05_Kelompok5_UAS

python run_demo.py                  # 1) dataset awal D1-D6: keputusan + trace + bandingkan expected P14 + metrik
python -m unittest discover -s tests -v   # 2) 39 test dengan assert sungguhan
python run_tests.py                 # 3) tabel evidence: ID | input | expected | actual | PASS/FAIL | alasan
python fault_injection.py           # 4) gangguan D3 + skenario pemulihan (state sebelum -> event -> sesudah)
python revision_evidence.py         # 5) bukti revisi: sebelum vs sesudah
python mutation_test.py             # 6) mutation test (bug sengaja disuntik ke salinan sementara)
python make_evidence.py             # semua di atas -> folder evidence/
```
Windows: ganti `python` dengan `py` bila perlu.

### Untuk live challenge (input baru tanpa mengubah kode)
```bash
# satu input; argumen yang tidak diisi dianggap None (data tidak tersedia -> VERIFY_STOP)
python -m device_help.cli one --sensor_ok 1 --temp_c 80 --power_led 1 --link_led 1 --ping_ok 1 --auth_ok 1

# ubah parameter: batas suhu
python -m device_help.cli one --temp-limit 75 --sensor_ok 1 --temp_c 78 --power_led 1 --link_led 1 --ping_ok 1 --auth_ok 1

# dataset CSV lain
python -m device_help.cli csv data/synthetic_edge_cases.csv

# satu kasus + feedback petugas berulang (gangguan), batas percobaan dapat diubah
python -m device_help.cli session --id D3 --sensor_ok 1 --temp_c 39 --power_led 1 --link_led 0 \
       --ping_ok 0 --auth_ok 0 --feedback link_led=0 --max-attempt 2
```

## Struktur
```
device_help/engine.py   validasi, aturan (RULES), diagnose() [inti], format_decision() [explanation],
                        open_case()/monitor_feedback() [state & feedback]
device_help/loader.py   pembaca CSV (BOM, CRLF, token None/kosong/unknown)
device_help/baseline.py baseline pembanding (cek berurutan tanpa validasi & keselamatan)
device_help/cli.py      antarmuka baris perintah untuk demo/live challenge
data/                   K05_DEVICE_HELP.csv, expected_P14.csv, synthetic_edge_cases.csv
tests/                  cases.py (definisi kasus + expected), test_engine.py (unittest)
revision/               engine_v1_snapshot.py = kode SEBELUM revisi (bukti)
evidence/               keluaran aktual semua skrip di atas
docs/                   CATATAN_REVISI, SYSTEM_CARD, RISK_REGISTER, AI_USAGE_LOG, CONTRIBUTIONS, refleksi, PANDUAN_UAS
```

## Pemetaan ke Modul 15
| Soal | Lokasi |
|---|---|
| 1 Input & validasi | `validate_record()`, `loader.py` (tes T9–T12, T19–T24, T39) |
| 2 Metode utama (bukan per-ID) | `diagnose()` + `RULES` (tes T29) |
| 3 Pemisahan fungsi | validation / diagnose / format_decision / open_case + monitor_feedback |
| 4 Bukti hasil normal | `evidence/01_trace_dataset_awal.txt` |
| 5 Enam kategori tes | `evidence/03_tabel_tes_actual.md` |
| 6 Fault injection & recovery | `evidence/04_fault_injection.txt` |
| 7 Revisi berbasis bukti | `docs/CATATAN_REVISI.md`, `evidence/05_revisi_sebelum_sesudah.md`, `evidence/06_mutation_test.md` |
| 8 Evaluasi vs baseline | bagian akhir `evidence/03_tabel_tes_actual.md` |
| 9 README & system card | file ini, `docs/SYSTEM_CARD.md`, `docs/AI_USAGE_LOG.md` |

## Asal data
| Data | Asal |
|---|---|
| `data/K05_DEVICE_HELP.csv` | kartu kasus K05 dari dosen (data awal D1–D6), dipakai tanpa diubah |
| `data/expected_P14.csv` | worked example manual pada laporan P14 Kelompok 5 (bagian 6) |
| `data/synthetic_edge_cases.csv` | dataset sintetis buatan sendiri (E01–E15), ditulis tangan, mencakup boundary/invalid/missing/konflik; kolom `expected` ditetapkan sebelum program dijalankan |
| Kasus uji T1–T14 | rencana pengujian P14 bagian 7; T15–T39 ditambahkan pada P15 |

## Batas klaim
Semua keputusan adalah **rekomendasi hasil simulasi** pada data sintetis. Hasil `READY` berarti "pembacaan yang dilaporkan
normal menurut aturan", **bukan** bukti bahwa perangkat sudah diperbaiki atau aman secara fisik. Lihat `docs/SYSTEM_CARD.md`
untuk keterbatasan dan `docs/AI_USAGE_LOG.md` untuk bagian yang dibantu AI.
