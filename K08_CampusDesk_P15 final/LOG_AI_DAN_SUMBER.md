# Log Penggunaan AI dan Sumber

## Sumber referensi
1. Bank 8 Kasus (K08) — studi kasus CAMPUS-DESK, dasar pengembangan prototipe.
2. Modul Pertemuan 14 dan Soal P14 Sistem Cerdas — kerangka proposal dan expected result.
3. Modul Pertemuan 15 Sistem Cerdas (DAIS21W) dan dokumen UAS SC 2026 — ketentuan prototipe, pengujian, dan presentasi.
4. Russell, S. J., & Norvig, P. (2021). *Artificial Intelligence: A Modern Approach* (4th ed.). Pearson. Dipakai untuk konsep agen, PEAS, dan agen refleks berbasis model.
5. Poole, D. L., & Mackworth, A. K. (2023). *Artificial Intelligence: Foundations of Computational Agents* (3rd ed.). Cambridge University Press.

## Sumber data
| Bagian | Sumber |
|---|---|
| Masalah, PEAS, state, aturan C1–R8, H7, trace M1–M6, tes 1–11, risk register 1–7, metrik dan baseline | Dokumen "PERTEMUAN 14 K08 SISCER FINAL" (karya kelompok) |
| Data M1–M6 dan klarifikasi M4 | Disalin dari trace P14 FINAL (sintetis) |
| Data stress 60/62 pesan | Dibangkitkan `evaluasi.make_stress(seed=15)` |
| Ragam kalimat baku/informal | Ditulis kelompok di `stub_intent.RAGAM` (sintetis) |
| Isi KB (lokasi, jam kantor 08.00–16.00, prosedur) | Sintetis, dibuat untuk prototipe; bukan informasi resmi kampus |

## Penggunaan AI
Alat: **Claude (Anthropic)** dan **ChatGPT (OpenAI)**.

| Bagian | Bantuan AI | Yang diperiksa kelompok |
|---|---|---|
| P14: penulisan dan penyuntingan dokumen | Merapikan bahasa, menemukan ketidaksesuaian antara PEAS, aturan, trace, tes, dan metrik | Isi dan keputusan desain ditentukan kelompok |
| Kode `campus_desk.py`, `stub_intent.py`, tes, evaluasi, revisi, `demo_uas.py` | Draf kode dibuat dengan bantuan AI berdasarkan aturan P14 FINAL | Aturan dicocokkan dengan P14 FINAL; tes 1–11 disalin dari dokumen; semua tes dijalankan ulang; expected tidak diubah agar PASS |
| Counterexample revisi (NaN, bool, koma desimal) | AI menunjukkan celah implementasi naif | Dibuktikan dengan menjalankan v1 vs v2 |
| Pemeriksaan kesesuaian P15 dengan P14 | AI membandingkan kode dengan PDF P14 FINAL dan menemukan perbedaan nama intent, urutan G1/C2, R8, H7 | Diperbaiki, lalu tes 1–11 dijalankan |
| Laporan, system card, cheat sheet, slide | Draf disusun dengan bantuan AI | Angka dicek terhadap `evidence/`; isi disesuaikan kelompok |

Semua angka di laporan berasal dari `python run_all.py` (lihat `evidence/00_ringkasan_run.txt`).
Kelompok bertanggung jawab memahami dan mampu menjelaskan seluruh kode.
