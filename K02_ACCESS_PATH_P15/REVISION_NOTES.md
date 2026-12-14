# Catatan Revisi P15

## Temuan 1 (bug alami): penutupan jalur yang salah tulis diabaikan diam-diam
- **Sebelum:** `--close BD`, `b-d`, `B–D` (tanda pisah panjang), atau `B-X` menghasilkan
  `SUCCESS GATE-B-D-LIB`, seolah tidak ada penutupan. Bukti: `evidence/before_revision/output_sebelum.txt`.
- **Akar masalah:** format yang tidak dikenali dilewati di `main.py`, dan edge yang tidak ada
  di graf tidak diperiksa di router.
- **Dampak:** pengguna dapat diarahkan ke jalur yang sudah dilaporkan ditutup.
- **Perubahan:** `parse_edge()` menolak format/edge tak dikenal; hasil `INVALID_INPUT`, tanpa rute.
- **Sesudah:** `evidence/output_sesudah_revisi.txt`; regresi T10. `B-D` yang benar tetap menghasilkan rute 9.

## Temuan 2: biaya terpakai negatif diterima
- **Sebelum:** `--current-cost -5` menghasilkan total 3.
- **Akar masalah:** hanya tipe integer yang diperiksa, rentangnya tidak.
- **Perubahan:** `validate_state()` mewajibkan angka hingga >= 0. Regresi: T11.

## Penyesuaian lain
| Aspek | Sebelum | Sesudah |
|---|---|---|
| Data | Graf ditulis di kode | Dibaca dari `data/K02_ACCESS_PATH.csv` |
| Simpul dikenal | Daftar tetap di kode | Diturunkan dari CSV |
| Validasi data | Hanya atribut kosong | Header, kode, duplikat, cost, no_stairs |
| Fungsi | Gabung dalam satu berkas | validation, search, explanation, state |
| Unknown | SUCCESS tanpa peringatan khusus | Peringatan R7 dan perlu verifikasi manusia |

Catatan: CSV diawali BOM, sehingga dibaca dengan `utf-8-sig` agar kolom pertama tetap bernama `from`.
