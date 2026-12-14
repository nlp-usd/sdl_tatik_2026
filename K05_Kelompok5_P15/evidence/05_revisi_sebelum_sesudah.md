# Revisi berbasis bukti

Kelemahan: R1a (P14) memvalidasi SEMUA field sebelum aturan keselamatan, sehingga satu field tak relevan yang rusak menutupi bahaya yang sudah pasti.

| Tes | Expected | Sebelum revisi (v1) | Sesudah revisi (v2) | Catatan |
|---|---|---|---|---|
| T16 | STOP_ESCALATE | VERIFY_STOP **FAIL** | STOP_ESCALATE PASS | suhu 85 PASTI berbahaya, power_led rusak |
| T17 | STOP_ESCALATE | VERIFY_STOP **FAIL** | STOP_ESCALATE PASS | sensor_ok=0 PASTI rusak, suhu tak terbaca |
| T18 | STOP_ESCALATE | VERIFY_STOP **FAIL** | STOP_ESCALATE PASS | sensor_ok=0 PASTI rusak, ping_ok tak terbaca |
| T19 | VERIFY_STOP | VERIFY_STOP PASS | VERIFY_STOP PASS | regresi: indikator None pada suhu aman tetap VERIFY_STOP |
| T9 | VERIFY_STOP | VERIFY_STOP PASS | VERIFY_STOP PASS | regresi: sensor_ok=2 tetap VERIFY_STOP |
| T13 | STOP_ESCALATE | STOP_ESCALATE PASS | STOP_ESCALATE PASS | regresi: konflik tetap STOP_ESCALATE |

## Trace T16 sebelum revisi
```
[T16] action=VERIFY_STOP  state=STOPPED  rule=R1a
  validasi : INVALID (power_led: nilai kosong/None)
  trace    :
    R1a         COCOK   IF ada field wajib yang None/di luar domain/bukan angka  | sensor_ok=1, temp_c=85, power_led=None, link_led=1, ping_ok=1, auth_ok=1
  alasan   : data tidak valid: INVALID (power_led: nilai kosong/None)
  saran    : BERHENTI sementara. Data tidak dapat dipercaya; verifikasi pembacaan sensor/indikator lalu masukkan data baru. Sistem tidak menebak nilai.
```

## Trace T16 sesudah revisi
```
[T16] action=STOP_ESCALATE  state=STOPPED  rule=R1b-temp
  validasi : INVALID (power_led: nilai kosong/None)
  trace    :
    R1b-sensor     lewati  IF sensor_ok = 0  | sensor_ok=1
    R1a-kritis     lewati  IF sensor_ok atau temp_c None/di luar domain/bukan angka  | sensor_ok=1, temp_c=85
    R1b-temp       COCOK   IF temp_c >= batas suhu  | temp_c=85
  alasan   : temp_c=85 >= batas 80 (berbahaya)
  saran    : BERHENTI. Jangan lanjutkan diagnosis atau menyalakan perangkat; eskalasikan ke teknisi.
  catatan  : data lain juga bermasalah (power_led: nilai kosong/None); tidak dipakai untuk keputusan ini, verifikasi setelah ditangani teknisi
```
