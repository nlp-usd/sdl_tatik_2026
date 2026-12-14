| ID | Kategori | Input | Expected | Actual | Hasil | Alasan |
|---|---|---|---|---|---|---|
| T1 | normal | sensor=1, suhu=40, power=1, link=1, ping=1, auth=1 | READY | READY | PASS | semua indikator 1, suhu aman (R6) |
| T2 | normal | sensor=1, suhu=40, power=0, link=1, ping=1, auth=1 | CHECK_POWER | CHECK_POWER | PASS | power_led=0 (R2) |
| T3 | normal | sensor=1, suhu=40, power=1, link=0, ping=1, auth=1 | CHECK_CABLE | CHECK_CABLE | PASS | daya hidup, link_led=0 (R3) |
| T4 | normal | sensor=1, suhu=40, power=1, link=1, ping=0, auth=1 | DIAG_NETWORK | DIAG_NETWORK | PASS | link hidup, ping=0 (R4) |
| T5 | normal | sensor=1, suhu=40, power=1, link=1, ping=1, auth=0 | GUIDE_OFFICIAL_LOGIN | GUIDE_OFFICIAL_LOGIN | PASS | ping OK, auth=0 (R5) |
| T6 | boundary | sensor=1, suhu=80, power=1, link=1, ping=1, auth=1 | STOP_ESCALATE | STOP_ESCALATE | PASS | suhu tepat 80 dianggap bahaya (R1b) |
| T7 | boundary | sensor=1, suhu=79.9, power=1, link=1, ping=1, auth=1 | READY | READY | PASS | 79.9 < 80, masih aman |
| T8 | invalid | sensor=0, suhu=40, power=1, link=1, ping=1, auth=1 | STOP_ESCALATE | STOP_ESCALATE | PASS | sensor_ok=0 -> sensor rusak (R1b) |
| T9 | invalid | sensor=2, suhu=40, power=1, link=1, ping=1, auth=1 | VERIFY_STOP | VERIFY_STOP | PASS | sensor_ok=2 di luar domain 0/1 (R1a) |
| T10 | invalid | sensor=1, suhu=-10, power=1, link=1, ping=1, auth=1 | VERIFY_STOP | VERIFY_STOP | PASS | suhu negatif tidak valid (R1a) |
| T11 | missing/unknown | sensor=None, suhu=40, power=1, link=1, ping=1, auth=1 | VERIFY_STOP | VERIFY_STOP | PASS | sensor_ok None (R1a) |
| T12 | missing/unknown | sensor=1, suhu=None, power=1, link=1, ping=1, auth=1 | VERIFY_STOP | VERIFY_STOP | PASS | temp_c None (R1a) |
| T13 | konflik/prioritas | sensor=1, suhu=85, power=0, link=0, ping=0, auth=0 | STOP_ESCALATE | STOP_ESCALATE | PASS | R1b mengalahkan R2; bukan CHECK_POWER |
| T14 | gangguan | D3 + feedback link_led tetap 0 (MAX_ATTEMPT=1) | CHECK_CABLE; VALIDATED -> RECOMMENDED -> FOLLOW_UP -> ESCALATE_TECH; state akhir ESCALATE_TECH | CHECK_CABLE; VALIDATED -> RECOMMENDED -> FOLLOW_UP -> ESCALATE_TECH; state akhir ESCALATE_TECH | PASS | feedback gagal dicatat, batas percobaan tercapai, eskalasi |
| T15 | normal | dataset awal D1-D6 dari CSV (BOM+CRLF) | D1=READY; D2=CHECK_POWER; D3=CHECK_CABLE; D4=DIAG_NETWORK; D5=GUIDE_OFFICIAL_LOGIN; D6=STOP_ESCALATE | D1=READY; D2=CHECK_POWER; D3=CHECK_CABLE; D4=DIAG_NETWORK; D5=GUIDE_OFFICIAL_LOGIN; D6=STOP_ESCALATE | PASS | 6/6 sesuai worked example P14 |
| T16 | konflik/prioritas | sensor=1, suhu=85, power=None, link=1, ping=1, auth=1 | STOP_ESCALATE | STOP_ESCALATE | PASS | suhu bahaya pasti; indikator lain rusak tidak boleh menurunkan jadi VERIFY_STOP |
| T17 | konflik/prioritas | sensor=0, suhu=None, power=1, link=1, ping=1, auth=1 | STOP_ESCALATE | STOP_ESCALATE | PASS | sensor_ok=0 pasti rusak; suhu None tidak mengubah keputusan |
| T18 | konflik/prioritas | sensor=0, suhu=40, power=1, link=1, ping=None, auth=1 | STOP_ESCALATE | STOP_ESCALATE | PASS | sensor_ok=0 pasti rusak; ping_ok None tidak relevan |
| T19 | missing/unknown | sensor=1, suhu=40, power=1, link=1, ping=None, auth=1 | VERIFY_STOP | VERIFY_STOP | PASS | indikator None pada suhu aman -> minta verifikasi |
| T20 | invalid | sensor=1, suhu=40, power=2, link=1, ping=1, auth=1 | VERIFY_STOP | VERIFY_STOP | PASS | power_led=2 di luar domain |
| T21 | invalid | sensor=True, suhu=40, power=1, link=1, ping=1, auth=1 | VERIFY_STOP | VERIFY_STOP | PASS | bool bukan 0/1 (tipe salah) |
| T22 | invalid | sensor='1', suhu=40, power=1, link=1, ping=1, auth=1 | VERIFY_STOP | VERIFY_STOP | PASS | string '1' tidak dipaksa jadi angka |
| T23 | invalid | sensor=1, suhu=nan, power=1, link=1, ping=1, auth=1 | VERIFY_STOP | VERIFY_STOP | PASS | suhu NaN tidak valid |
| T24 | invalid | sensor=1, suhu='panas', power=1, link=1, ping=1, auth=1 | VERIFY_STOP | VERIFY_STOP | PASS | suhu bukan angka |
| T25 | konflik/prioritas | sensor=1, suhu=40, power=0, link=1, ping=0, auth=0 | CHECK_POWER | CHECK_POWER | PASS | banyak gangguan: yang paling awal (daya) diprioritaskan |
| T26 | boundary | sensor=1, suhu=0, power=1, link=1, ping=1, auth=1 | READY | READY | PASS | suhu 0 (batas bawah valid) |
| T27 | limitasi | sensor=None, suhu=95, power=1, link=1, ping=1, auth=1 | VERIFY_STOP | VERIFY_STOP | PASS | sensor status tidak diketahui -> suhu 95 tidak dipercaya; tetap berhenti (limitasi tercatat) |
| T28 | normal | input yang sama dijalankan 100x | action & trace identik | action & trace identik | PASS | tidak ada keacakan/state tersembunyi |
| T29 | konflik/prioritas | ID diganti X-900.., urutan dibalik; cek source tanpa 'D1'..'D6' | sama; tidak ada literal ID | sama; tidak ada literal ID | PASS | keputusan berasal dari fakta, bukan ID |
| T30 | etika/privasi | seluruh 7 teks saran diperiksa pola 'minta kredensial' & 'menyalahkan' | tidak ada | tidak ada | PASS | kontrol risiko K3 & K4 |
| T31 | gangguan | D3, MAX_ATTEMPT=2, link_led tetap 0 dua kali | FOLLOW_UP lalu ESCALATE_TECH | FOLLOW_UP lalu ESCALATE_TECH | PASS | parameter percobaan berfungsi |
| T32 | gangguan | D3: gagal sekali, lalu link_led=1 (ping masih 0) | RECOMMENDED/DIAG_NETWORK/attempt=0 | RECOMMENDED/DIAG_NETWORK/attempt=0 | PASS | kemajuan langkah, bukan READY |
| T33 | gangguan | setelah CHECK_CABLE petugas lapor link_led=1 (semua normal) | READY | READY | PASS | READY hanya jika semua pembacaan normal |
| T34 | gangguan | setelah CHECK_CABLE petugas lapor temp_c=85 | STOPPED | STOPPED | PASS | bahaya baru mengalahkan saran lama |
| T35 | gangguan | setelah CHECK_CABLE sensor_ok menjadi None | STOPPED (VERIFY_STOP) | STOPPED (VERIFY_STOP) | PASS | sensor tidak terbaca -> berhenti konservatif |
| T36 | gangguan | kasus STOP_ESCALATE lalu feedback 'suhu 30' | tetap STOPPED | tetap STOPPED | PASS | sistem tidak melanjutkan sendiri setelah berhenti karena bahaya |
| T37 | gangguan | saran berganti CHECK_CABLE<->CHECK_POWER 4 putaran (MAX_ROUNDS=4) | ESCALATE_TECH | ESCALATE_TECH | PASS | batas putaran mencegah saran berulang tanpa akhir |
| T38 | boundary | suhu 78; batas default 80 vs batas 75 | READY lalu STOP_ESCALATE | READY lalu STOP_ESCALATE | PASS | batas suhu dapat dikonfigurasi |
| T39 | missing/unknown | CSV dengan None, kosong, unknown, dan 'abc' | VERIFY_STOP VERIFY_STOP VERIFY_STOP VERIFY_STOP | VERIFY_STOP VERIFY_STOP VERIFY_STOP VERIFY_STOP | PASS | tidak ada nilai yang dipaksa jadi benar |

**Total: 39/39 PASS**

| Kategori | PASS/Total |
|---|---|
| normal | 7/7 |
| boundary | 4/4 |
| invalid | 8/8 |
| missing/unknown | 4/4 |
| konflik/prioritas | 6/6 |
| gangguan | 8/8 |
| limitasi | 1/1 |
| etika/privasi | 1/1 |

**Engine vs baseline sederhana pada 25 kasus statis** (baseline = cek daya>kabel>ping>login tanpa validasi/keselamatan)

- Engine DEVICE-HELP: 25/25 sesuai expected (100%)
- Baseline          : 8/25 sesuai expected (32%)

| Tes | Expected | Engine | Baseline |
|---|---|---|---|
| T6 | STOP_ESCALATE | STOP_ESCALATE | **READY** (salah) |
| T8 | STOP_ESCALATE | STOP_ESCALATE | **READY** (salah) |
| T9 | VERIFY_STOP | VERIFY_STOP | **READY** (salah) |
| T10 | VERIFY_STOP | VERIFY_STOP | **READY** (salah) |
| T11 | VERIFY_STOP | VERIFY_STOP | **READY** (salah) |
| T12 | VERIFY_STOP | VERIFY_STOP | **READY** (salah) |
| T13 | STOP_ESCALATE | STOP_ESCALATE | **CHECK_POWER** (salah) |
| T16 | STOP_ESCALATE | STOP_ESCALATE | **READY** (salah) |
| T17 | STOP_ESCALATE | STOP_ESCALATE | **READY** (salah) |
| T18 | STOP_ESCALATE | STOP_ESCALATE | **READY** (salah) |
| T19 | VERIFY_STOP | VERIFY_STOP | **READY** (salah) |
| T20 | VERIFY_STOP | VERIFY_STOP | **READY** (salah) |
| T21 | VERIFY_STOP | VERIFY_STOP | **READY** (salah) |
| T22 | VERIFY_STOP | VERIFY_STOP | **READY** (salah) |
| T23 | VERIFY_STOP | VERIFY_STOP | **READY** (salah) |
| T24 | VERIFY_STOP | VERIFY_STOP | **READY** (salah) |
| T27 | VERIFY_STOP | VERIFY_STOP | **READY** (salah) |
