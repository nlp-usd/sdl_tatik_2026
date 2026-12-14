# Refleksi Individual (150–200 kata per anggota)

Nama / NIM: Benediktus Andito Wahyu Bagaskara / 255314068

Pertanyaan pemandu (jawab dalam satu paragraf ringkas, total 150–200 kata):

1. **Kontribusiku:** bagian apa yang paling kamu kerjakan (kode, tes, dokumen)? Apa yang kamu pelajari dari bagian lain yang dikerjakan temanmu?
   Aku paling banyak mengerjakan bagian pengujian cases.py, run_tests.py, dan mutation_test.py. Dari bagian yang dikerjakan temanku, aku belajar bahwa engine.py memutuskan lewat aturan berurutan, dan aturan pertama yang cocok langsung menang.

2. **Keputusan teknis:** satu keputusan yang kamu pahami alasannya. Contoh fakta nyata di proyek: urutan aturan membuat keselamatan mengalahkan diagnosis lain (T13);
   Yang paling kupahami alasannya adalah memecah aturan R1a menjadi R1a-kritis dan R1a-indikator. Awalnya satu indikator kosong, misalnya power_led, bisa menutupi suhu 85 °C sehingga sistem hanya meminta verifikasi data (tes T16–T18 gagal). Setelah dipecah, bahaya yang sudah pasti selalu dicek lebih dulu.

3. **Keterbatasan:** satu hal yang tidak bisa dilakukan sistem dan akibatnya bagi pengguna. Contoh: hanya melaporkan kegagalan pertama menurut urutan; percaya pada flag sensor.
   Sistem percaya pada flag sensor_ok. Jika status sensor tidak diketahui dan suhu 95 (T27), hasilnya hanya VERIFY_STOP, sehingga petugas bisa kurang waspada. Selain itu, READY hanya berarti pembacaan tampak normal, bukan perangkat sudah diperbaiki secara fisik.

4. **Perbaikan:** apa yang akan kamu ubah jika ada waktu lagi, dan bagaimana mengujinya.
   Akan menambah aturan untuk kasus T27. Aku menulis tes barunya dulu, lalu memastikan 39 tes lama tetap lulus.

5. **Bantuan AI:** bagian mana yang dibantu AI, dan bagaimana kamu memastikan kamu paham/memverifikasinya.
   Kode dan dokumen awal dibuat dengan bantuan Claude, termasuk komentar penjelasan di kode. Aku memastikan paham dengan membaca engine.py, menjalankan unittest dan demo sendiri, lalu mencoba input baru lewat CLI sambil menebak hasilnya lebih dulu.
