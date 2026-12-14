# System Card – CAMPUS-DESK (K08)

**Tujuan.** Merekomendasikan satu respons informasi yang dapat dijelaskan untuk pertanyaan layanan laboratorium: lokasi ruang, panduan reset kata sandi, informasi alat, prosedur akses, jam kantor, dan kontak petugas. Menyetujui akses, mereset akun, dan menyelesaikan pertanyaan ambigu tetap keputusan petugas helpdesk.

**Jenis sistem.** Agen refleks berbasis model sederhana dengan aturan berurutan C1 → G1 → C2 → R1–R8 (P14 FINAL), ditambah F1/F2 untuk feedback dan batas klarifikasi. Intent dan confidence berasal dari *classifier stub* (`stub_intent.py`, kata kunci). Kelompok tidak melatih model NLP.

**Input → output.** Pesan (`msg_id, text, intent, confidence, authorized, office_open`) → tepat satu aksi dari 8 aksi sah + kode aturan + explanation trace + entri audit (tanpa teks pesan).

**Kemampuan yang terbukti** (evidence/, Python 3.14.7, seed 15):
- trace M1–M6 dan klarifikasi M4 identik dengan P14 FINAL (7 entri audit);
- 17/17 kasus (termasuk tes 1–11 P14) dan 33/33 unittest PASS;
- 1.440 kombinasi input masing-masing memperoleh satu aksi sah;
- baseline P14 benar 4/6, agen 6/6;
- pada 122 pesan sintetis: 0 prosedur akses ke pengguna tidak berwenang dan 0 input tidak pasti yang dijawab.

**Batas.**
1. Agen memercayai intent stub. Contoh: "izin masuk ruang server" dikenali ROOM_INFO 0,80, sehingga yang diberikan informasi lokasi, bukan DENY_ESCALATE.
2. Kalimat informal/typo lebih sering diminta klarifikasi: 6/12, dibanding 1/12 untuk kalimat baku. Ambang 0,75 belum dikalibrasi; 35/60 pesan sintetis diklarifikasi.
3. Otorisasi dan status kantor dipercaya dari input tanpa verifikasi identitas.
4. KB dan jam kantor sintetis.
5. Belum diuji dengan pengguna nyata.

**Risiko utama dan kontrol.**
- Akses tanpa izin: G1 diperiksa sebelum confidence.
- Jawaban keliru pada pesan ambigu: C1/C2.
- Privasi: agen tidak meminta kata sandi dan audit tidak menyimpan teks.
- Automation bias: respons berlabel informasi; DENY_ESCALATE dan ESCALATED diteruskan ke petugas.
- Pesan berulang: maksimal 2 klarifikasi, lalu jalur petugas.

**Human oversight.** Petugas menangani semua DENY_ESCALATE, ESCALATED, dan INVALID, memverifikasi otorisasi, dan dapat mengabaikan rekomendasi. Agen tidak membuka pintu, tidak mengubah/mereset akun, dan tidak mengirim pesan nyata. Semua respons adalah **simulasi**.

**Data.** Seluruhnya sintetis; tidak ada nama, NIM, atau kata sandi nyata. Sumber: dokumen P14 FINAL K08 dan generator seed 15.
