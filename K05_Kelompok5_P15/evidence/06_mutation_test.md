| Mutan | Hasil test suite | Status |
|---|---|---|
| M1 boundary suhu: >= jadi > | GAGAL (bug terdeteksi) | TERBUNUH |
| M2 prioritas: aturan suhu diturunkan di bawah R2 | GAGAL (bug terdeteksi) | TERBUNUH |
| M3 eskalasi: >= jadi > pada batas percobaan | GAGAL (bug terdeteksi) | TERBUNUH |
| M4 validasi: suhu negatif diterima | GAGAL (bug terdeteksi) | TERBUNUH |
| M5 validasi: bool diterima sebagai 0/1 | GAGAL (bug terdeteksi) | TERBUNUH |
| M6 keselamatan: sensor_ok=0 tidak lagi menghentikan | GAGAL (bug terdeteksi) | TERBUNUH |

Mutation score: 6/6 mutan terbunuh; implementasi asli kembali lulus penuh.
