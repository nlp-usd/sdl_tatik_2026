# Catatan Risiko (pembaruan dari P14; skor = L x S)
| ID | Risiko | L | S | Skor | Kontrol P15 | Bukti | Sisa risiko |
|---|---|---|---|---|---|---|---|
| R01 | Peta sintetis tidak sesuai lapangan | 3 | 4 | 12 | Catatan batas pada trace | trace_awal.txt | Perlu survei fisik |
| R02 | Penutupan tidak diperbarui | 3 | 4 | 12 | close_edge + replan | T06, T07 | Input masih manual |
| R03 | Privasi lokasi | 2 | 3 | 6 | Tanpa identitas pengguna | kode | Berlaku untuk prototipe |
| R04 | Hanya menilai tangga | 3 | 4 | 12 | Dinyatakan di system card | SYSTEM_CARD.md | Atribut belum ada |
| R05 | Terlalu percaya pada hasil | 3 | 4 | 12 | Peringatan dan eskalasi | T08 | Bergantung pengguna |
| R06 | Komputasi pada graf besar | 2 | 2 | 4 | UCS dengan visited set | trace (waktu) | Belum diuji graf besar |
| R07 (baru) | Laporan penutupan salah tulis diabaikan | 3 | 4 | 12 | Penolakan ketat | T10 | Salah pilih edge yang valid tetap mungkin |

Nilai L dan S adalah penilaian kelompok, bukan hasil pengukuran. 
