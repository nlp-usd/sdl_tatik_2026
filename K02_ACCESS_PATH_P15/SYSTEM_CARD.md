# System Card: ACCESS-PATH (K02)

**Tujuan.** Menyarankan rute termurah tanpa tangga pada graf yang diketahui.

**Input -> output.** CSV graf, posisi, tujuan, penutupan, biaya terpakai -> status, rute, biaya, alasan.

**Metode.** Filter constraint lalu UCS; seri diputus secara alfabetis. Bukan model ML.

**Kemampuan.** Menolak input salah, mengarantina atribut unknown/invalid, replanning dari posisi aktual,
berhenti dan eskalasi bila tidak ada rute legal.

**Evaluasi.** Baseline tanpa filter: GATE-A-C-LIB biaya 6 (ilegal). Sistem: biaya 8 (legal), sama dengan
minimum brute force. Hasil tes: `evidence/test_table.md`.

**Batas dan konsekuensi bagi pengguna.**
1. Hanya atribut tangga; kemiringan, lebar, dan permukaan tidak dinilai. Rute "legal" bisa tetap sulit
   bagi pengguna kursi roda.
2. Penutupan harus dimasukkan manual. Jika terlambat, pengguna dapat diarahkan ke jalur tertutup.
3. Peta dan biaya sintetis; biaya bukan jarak atau waktu. Pengguna tidak boleh memakainya untuk
   memperkirakan lama perjalanan atau menganggap jalur sudah aman.
4. Posisi hanya di simpul. Penutupan saat pengguna berada di tengah jalur tidak ditangani.

**Risiko.** Ketergantungan berlebihan, data usang, privasi lokasi (prototipe tidak menyimpan identitas;
berkas bukti hanya memuat posisi sintetis).

**Human oversight.** Petugas memverifikasi kondisi fisik dan data unknown; pengguna memutuskan akhir.
Pergerakan dalam program hanyalah simulasi, bukan bukti perjalanan fisik berhasil.
