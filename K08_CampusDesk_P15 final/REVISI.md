# Catatan Revisi Berbasis Bukti (P15)

Bukti dapat diulang: `python revisi/revisi_dan_mutasi.py` (hasil tersimpan di `evidence/04_revisi_dan_mutasi.txt`).

## Penyesuaian desain dari dokumen P14
Tidak ada aturan P14 FINAL yang diubah. Implementasi mengikuti urutan C1 → G1 → C2 → R1–R8, H7 (authorized ≠ 1 = tidak berwenang, office None = tutup, nilai kantor lain tidak valid), dan trace M1–M6. Tambahan P15 hanya menerjemahkan kontrol risiko P14 menjadi kode:

| Tambahan | Dasar di P14 FINAL | Pengaruh pada trace M1–M6 |
|---|---|---|
| F1: feedback tidak membantu → jalur petugas (ESCALATED) | Aksi `record_feedback`: "jika tidak membantu, agen menawarkan jalur petugas manusia" | Tidak ada |
| F2: klarifikasi ke-2 masih tidak jelas → jalur petugas | Risiko 6: "batas percobaan klarifikasi" | Tidak ada |
| V0: ID kosong/duplikat → INVALID | Asumsi validasi input; mencegah record tertimpa di audit | Tidak ada |
| `stub_intent.py` | A1 dan rencana kerja P15 (modul stub intent) | Tidak dipakai pada M1–M6 (intent dari dokumen) |

## Kelemahan yang ditemukan
Aturan P14 sudah benar di atas kertas. Kelemahan muncul saat aturan diterjemahkan ke Python. Implementasi pertama (v1) memakai perbandingan biasa (`confidence < 0.75`, `authorized == 1`) dan `float()` biasa tanpa memeriksa tipe data. Counterexample:

| ID | Input | v1 (sebelum) | v2 (sesudah) |
|---|---|---|---|
| CE1 | ROOM_INFO, confidence NaN (sel rusak hasil ekspor) | R1 INFO_ROOM (C2 terlewati) | C2 ASK_CLARIFY |
| CE2 | ROOM_INFO, confidence `True` | R1 INFO_ROOM | C2 ASK_CLARIFY |
| CE3 | ACCESS_REQUEST 0,97, authorized `True` | **R4 INFO_ACCESS_PROCEDURE** (melanggar H1) | G1 DENY_ESCALATE |
| CE4 | Membaca `messages_base.csv` yang memakai "0,94" seperti dokumen P14 | crash `ValueError` | M1 terbaca, R1 INFO_ROOM |

## Akar penyebab
1. `NaN < 0.75` dan `NaN > 1` selalu False, sehingga NaN lolos C2.
2. Di Python `True == 1` dan `True` adalah angka, sehingga bool lolos sebagai otorisasi dan sebagai confidence.
3. `float("0,94")` gagal karena dokumen P14 memakai koma desimal.

## Perubahan
- `validate_message`:
  - confidence wajib angka nyata terhingga 0–1 dan bukan bool; selain itu ditandai tidak valid, lalu C2.
  - authorized/office_open wajib int 0/1 atau None; selain itu ditandai tidak valid. G1 tetap menolak akses, sedangkan pesan lain masuk C2 (H7).
- `load_messages_csv` menerima `0,94` dan `0.94`. Nilai yang tidak bisa diparse ditandai `InvalidValue`, tidak ditebak.
- Hasil trace M1–M6 tidak berubah.

## Tes regresi
- T12 (confidence rusak): v1 **FAIL** → v2 **PASS**.
- T13 (flag tidak valid, H7): v1 **FAIL** → v2 **PASS**.
- T16 (dataset P14): v1 **FAIL (ValueError)** → v2 **PASS**.
- Unittest `test_cakupan_semua_kombinasi`: 1.440 kombinasi, masing-masing tepat satu aksi sah dan lolos goal test.

## Mutation test (terpisah, implementasi benar dikembalikan)
| Mutan | Perubahan | Tes yang menangkap | Pada mutan | Setelah dikembalikan |
|---|---|---|---|---|
| M-a | C2 `<` ambang → `<=` ambang | T2 (boundary 0,75) | FAIL | PASS |
| M-b | Urutan G1 dan C2 ditukar | T8 (ACCESS_REQUEST 0,50 tanpa otorisasi) | FAIL | PASS |
