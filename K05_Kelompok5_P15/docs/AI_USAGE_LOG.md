# Log Penggunaan AI & Sumber

## Alat AI yang digunakan

| Tanggal     | Alat   | Tujuan                                                                                    |
| ----------- | ------ | ----------------------------------------------------------------------------------------- |
| 11 Des 2026 | Claude | Membantu memahami tugas, membantu membangun kerangka program dan menjelaskan panduan demo |

## Bagian yang dibuat oleh kelompok

- Kartu kasus K05 dan data awal
- Laporan P14 (PEAS, problem formulation, aturan, rencana tes T1–T14, risk register K1–K5, worked example): ditulis kelompok; P15 mengikuti desain tersebut (MAX_ATTEMPT=1, urutan R1–R6, F1/F2).
- laporan Final
- Menjalankan ulang tes, menulis refleksi

## Perubahan desain yang dibuat saat P15

- Revisi urutan validasi/keselamatan.
- Penambahan batas total putaran feedback `MAX_ROUNDS` dan K6–K7 pada risk register.

## Asal angka

Batas suhu 80 °C, aturan prioritas, dan data D1–D6: kartu kasus/P14. Tidak ada angka hasil pengukuran nyata. Waktu eksekusi diukur dengan `time.perf_counter` pada mesin yang menjalankan `run_demo.py` (nilai bergantung mesin).
