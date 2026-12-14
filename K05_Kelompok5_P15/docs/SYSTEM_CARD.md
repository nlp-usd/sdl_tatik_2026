# System Card — DEVICE-HELP (K05)

**Tujuan.** Membantu petugas helpdesk lab kampus memilih langkah pemeriksaan perangkat secara berurutan dan aman, dengan alasan yang dapat ditelusuri. Sistem hanya memberi **rekomendasi**.

**Jenis sistem.** Rule engine berprioritas (forward chaining) + explanation trace. Bukan model ML; tidak ada pelatihan.

**Input.** Satu record: `sensor_ok` (0/1), `temp_c` (angka ≥ 0), `power_led`, `link_led`, `ping_ok`, `auth_ok` (0/1). Dari CSV atau CLI; nilai kosong/None/unknown dibaca sebagai *tidak tersedia*. Feedback petugas berupa pembacaan baru (parsial).

**Output.** Satu aksi: `STOP_ESCALATE`, `VERIFY_STOP`, `CHECK_POWER`, `CHECK_CABLE`, `DIAG_NETWORK`, `GUIDE_OFFICIAL_LOGIN`, atau `READY`; status validasi; trace aturan; teks saran; audit log state (`UNVERIFIED → VALIDATED → RECOMMENDED/STOPPED/READY → FOLLOW_UP → ESCALATE_TECH`).

**Kemampuan.** Memvalidasi tipe/rentang tanpa memaksa data salah menjadi benar; mengutamakan keselamatan (sensor rusak atau suhu ≥ 80 °C berhenti lebih dulu); menjelaskan aturan mana yang cocok/dilewati; mencatat feedback gagal dan eskalasi setelah batas percobaan (default 1, dapat diubah); berhenti saat ada bahaya baru.

**Batas (tidak mampu).** (1) Hanya melaporkan *kegagalan pertama* menurut urutan aturan; gangguan lain di bawahnya baru muncul setelah langkah itu selesai. (2) Percaya pada flag `sensor_ok` dan angka yang dimasukkan petugas; sensor yang melapor "normal" padahal salah tidak terdeteksi. (3) "Feedback gagal" hanya berarti rekomendasi yang sama bertahan; tidak membedakan salah langkah vs gangguan sementara, sehingga dapat memicu eskalasi lebih awal. Ambang 80 °C, MAX_ATTEMPT, dan aturan adalah asumsi simulasi dari kartu kasus, belum dikalibrasi pada perangkat nyata.

**Risiko & kontrol.** Lihat `RISK_REGISTER.md`. Ringkas: data buruk → `VERIFY_STOP`; bahaya pasti tidak diturunkan oleh data lain yang rusak (revisi P15); saran tidak berulang tanpa batas; sistem tidak pernah meminta/menyimpan password atau token (T5, T30); bahasa saran netral, tidak menyalahkan pengguna; aturan sama untuk semua perangkat (fairness, T29).

**Human oversight.** Petugas menjalankan semua tindakan fisik dan memverifikasi; kasus berbahaya/eskalasi diteruskan ke teknisi; setelah `STOPPED` sistem tidak lanjut sendiri walau ada laporan "normal" (T36). `READY` hanyalah rekomendasi.

**Evaluasi.** 39/39 tes PASS (normal, boundary, invalid, missing, konflik, gangguan, + etika & limitasi); dataset sintetis 15/15; 6/6 mutan terbunuh; baseline sederhana 8/25 pada kasus statis (gagal di semua kasus keselamatan/validasi). Waktu ±0,01 ms/perangkat. Dievaluasi hanya pada data sintetis; **tidak** diuji pada perangkat nyata.

**Aksesibilitas.** Keluaran teks sederhana berbahasa Indonesia, label aksi eksplisit, tanpa ketergantungan warna/ikon.

**Data & AI.** Data: kartu kasus dosen + dataset sintetis buatan kelompok. Pengembangan dibantu asisten AI; rincian di `AI_USAGE_LOG.md`.
