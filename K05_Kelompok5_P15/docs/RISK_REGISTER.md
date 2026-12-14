# Risk Register (dimutakhirkan pada P15/UAS)

Skala L (likelihood) dan S (severity) 1–4; skor = L×S. "Skor awal" dari P14; "Skor sisa" = penilaian setelah kontrol dan bukti tes P15 (penilaian tim, bukan pengukuran). PJ = penanggung jawab dari P14 (isi nama anggota).

| ID | Risiko (sebab → kejadian → dampak) | Awal | Kontrol di kode | Bukti uji (aktual) | Sisa | PJ |
|---|---|---|---|---|---|---|
| K1 | Sensor salah/hilang → saran dari data tak dapat dipercaya → saran keliru | 3×3=9 | `validate_record()`; invalid/None → `VERIFY_STOP`; `sensor_ok=0` → `STOP_ESCALATE` | T8–T12, T19–T24, T35, T39: semua PASS; tidak ada READY dari data invalid | 2×3=6 | B |
| K2 | Suhu ≥ 80 terlewat → perangkat tetap dinyalakan → kerusakan/bahaya listrik | 2×4=8 | aturan keselamatan prioritas tertinggi; batas inklusif (≥) | T6, T13, T34, T36, T38; mutan M1, M2 terbunuh | 1×4=4 | B |
| K3 | Saran berulang tanpa batas / bahasa menyalahkan → frustrasi, gangguan tak tertangani | 3×3=9 | `MAX_ATTEMPT`, `MAX_ROUNDS`; teks netral | T14, T31, T37, T30; mutan M3 terbunuh | 2×3=6 | A |
| K4 | Sistem meminta/menyimpan password/token → kredensial bocor | 2×4=8 | tidak ada field/fitur kredensial; `GUIDE_OFFICIAL_LOGIN` hanya arahkan ke jalur resmi | T5, T30 (pola pemeriksaan teks) | 1×4=4 | C |
| K5 | Prioritas aturan tidak konsisten → keputusan berbeda untuk input sama | 2×3=6 | urutan prioritas tetap; tanpa keacakan | T13, T25, T28, T29; mutan M2 terbunuh | 1×3=3 | C |
| **K6 (baru)** | Satu field tak relevan rusak (mis. `power_led=None`) menutupi bahaya pasti (suhu 85) → petugas hanya diminta "verifikasi data", bukan eskalasi | 2×4=8 | **revisi P15**: validasi dipecah (kritis vs indikator), bahaya pasti diurutkan sebelum validasi indikator; catatan trace untuk data lain yang rusak | T16–T18 FAIL pada v1, PASS pada v2 (`evidence/05`) | 1×4=4 | A |
| **K7 (baru)** | `READY` dibaca sebagai "sudah diperbaiki secara fisik" → klaim berlebihan | 2×3=6 | teks saran READY menyebut "rekomendasi, petugas tetap memverifikasi"; README/system card membatasi klaim | T33 (READY hanya jika semua pembacaan normal) | 2×2=4 | C |

**Risiko sisa yang diketahui:** sensor melapor normal padahal keliru (tak terdeteksi); `sensor_ok` tidak diketahui + suhu tinggi menghasilkan `VERIFY_STOP` (bukan `STOP_ESCALATE`), tercatat sebagai T27; ambang dan MAX_ATTEMPT belum dikalibrasi pada perangkat nyata.
