# Risk Register CAMPUS-DESK (dimutakhirkan P15)

Risiko 1–7, skor L/S, kontrol, dan penanggung jawab disalin dari P14 FINAL K08. Kolom "Bukti uji P15" menunjuk tes yang benar-benar dijalankan. Risiko 8–10 ditemukan saat P15.
L = likelihood, S = severity (1–4).

| No | Risiko (sebab → kejadian → dampak) | L | S | L×S | Kontrol | PJ | Bukti uji P15 |
|---|---|---|---|---|---|---|---|
| 1 | Intent salah dikenali → informasi tidak sesuai → pengguna menerima jawaban keliru | 2 | 3 | 6 | Ambang 0,75 dan C2 meminta klarifikasi | Bartolomeus | T3, T4, T7 PASS; evaluasi: 0 input tidak pasti dijawab |
| 2 | Permintaan akses tanpa otorisasi → prosedur akses diberikan → penyalahgunaan lab (safety) | 2 | 4 | 8 | G1 menolak dan meneruskan ke petugas; G1 di atas aturan informasi | Bartolomeus | T5, T8 DENY_ESCALATE; T9 hanya prosedur; 0 akses bocor (baseline 10–15); mutan "G1↔C2" ditangkap T8 |
| 3 | Pengguna mengirim kata sandi → tercatat di pesan/audit → privasi terganggu | 2 | 4 | 8 | Tidak meminta/menyimpan sandi; audit hanya field yang perlu | Satya | T15: "Rahasia123" tidak ada di audit; `check_invariants` H4 pada semua tes |
| 4 | Pesan kurang jelas/kosong → kebutuhan tidak terpahami → layanan tidak merata | 3 | 2 | 6 | ASK_CLARIFY, kesempatan menjelaskan ulang, jalur petugas | Benedictus | T6, T7, T10 PASS |
| 5 | Respons dianggap keputusan final → salah penanganan (human oversight) | 2 | 4 | 8 | Eskalasi untuk akses, akun, dan kasus tak terselesaikan; label "informasi, bukan keputusan" | Benedictus | T8, T11; F1 jalur petugas (T14, G9) |
| 6 | Jawaban kurang membantu → pesan sama terus dikirim → beban layanan (sustainability) | 2 | 2 | 4 | Respons konsisten, **batas percobaan klarifikasi**, jalur petugas | Satya | T10; batas 2 klarifikasi (T14, G4); feedback berulang ditolak (G10) |
| 7 | Bahasa informal/daerah/typo → confidence stub turun → kelompok pengguna tertentu terus diklarifikasi (fairness) | 3 | 3 | 9 | Klarifikasi sederhana; INFO_HUMAN_CONTACT/jam kantor selalu tersedia; uji ragam kalimat | Satya | `evidence/06`: informal 6/12 diklarifikasi vs baku 1/12 → **risiko terbukti**, perlu kalibrasi stub |
| 8 | Nilai rusak dari ekspor (NaN, bool, "0,94") → validasi naif terlewati → jawaban tanpa kepastian atau prosedur akses | 2 | 4 | 8 | Validasi tipe: angka nyata terhingga 0–1, flag int 0/1/None; loader koma desimal | Bartolomeus | Revisi CE1–CE4; T12, T13, T16 (v1 FAIL → v2 PASS) |
| 9 | Stub salah tetapi yakin → aturan memercayai intent → jawaban salah | 2 | 3 | 6 | Belum ada kontrol otomatis; feedback F1 dan tinjauan petugas | Benedictus | "izin masuk ruang server" → ROOM_INFO 0,80 → INFO_ROOM; challenge `ubah M3 intent=ROOM_INFO` (batas diakui) |
| 10 | Status kantor/klarifikasi berubah → riwayat ditulis ulang → audit tidak bisa dipercaya | 1 | 3 | 3 | Audit append-only; perubahan kantor hanya berlaku ke keputusan berikutnya | Bartolomeus | T10 (entri pertama utuh); G7–G8; unittest riwayat kantor |
