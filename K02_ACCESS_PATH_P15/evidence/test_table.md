| ID | Kategori | Input | Expected | Actual | Hasil | Alasan |
| --- | --- | --- | --- | --- | --- | --- |
| T01 | Normal | GATE ke LIB, CSV asli | GATE-B-D-LIB; biaya=8; total=8 | GATE-B-D-LIB; biaya=8; total=8 | PASS | Biaya legal minimum 3+2+3 |
| T02 | Boundary | Rute biaya 6 lewat A-C (no_stairs=0) | GATE-B-D-LIB; biaya=8; total=8 | GATE-B-D-LIB; biaya=8; total=8 | PASS | Biaya lebih murah tidak melewati batas legalitas |
| T03 | Invalid | posisi=XYZ | INVALID_INPUT | INVALID_INPUT | PASS | Kode simpul tidak dikenal |
| T04 | Missing/unknown | no_stairs B-D kosong | GATE-A-D-LIB; biaya=9; total=9 | GATE-A-D-LIB; biaya=9; total=9 | PASS | Unknown tidak dianggap aman |
| T05 | Konflik/prioritas | B-D ditutup; rute bertangga 6 tetap termurah | GATE-A-D-LIB; biaya=9; total=9 | GATE-A-D-LIB; biaya=9; total=9 | PASS | Legalitas dan penutupan di atas biaya |
| T06 | Gangguan | B-D ditutup, posisi GATE | GATE-A-D-LIB; biaya=9; total=9 | GATE-A-D-LIB; biaya=9; total=9 | PASS | Penutupan berlaku dua arah |
| T07 | Gangguan | B-D ditutup, posisi B, biaya 3 | B-GATE-A-D-LIB; biaya=12; total=15 | B-GATE-A-D-LIB; biaya=12; total=15 | PASS | Replan dari B; 3 tidak dihapus |
| T08 | Tidak ada rute | C-LIB dan D-LIB ditutup | NO_ROUTE | NO_ROUTE | PASS | Berhenti, tidak memaksakan rute |
| T09 | Tie-break | cost A-D diubah 4 menjadi 3 (dua rute = 8) | GATE-A-D-LIB; biaya=8; total=8 | GATE-A-D-LIB; biaya=8; total=8 | PASS | A sebelum B secara alfabetis |
| T10 | Regresi | penutupan salah ketik 'BD' | INVALID_INPUT | INVALID_INPUT | PASS | Penutupan tidak boleh diabaikan diam-diam |
| T11 | Regresi | cost_so_far=-5 | INVALID_INPUT | INVALID_INPUT | PASS | Biaya negatif mustahil |
| T12 | Invalid data | cost B-D = -2 | GATE-A-D-LIB; biaya=9; total=9 | GATE-A-D-LIB; biaya=9; total=9 | PASS | Record invalid dikarantina |
| T13 | Invalid data | header CSV salah | DATA_ERROR | DATA_ERROR | PASS | Struktur salah: seluruh proses dihentikan |
