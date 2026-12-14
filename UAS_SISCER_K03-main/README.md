
# K03 LAB-KIT – Sistem Cerdas untuk Perencanaan Persiapan Praktikum

## 1. Identitas Proyek

- **Nama Proyek:** LAB-KIT (Laboratory Preparation Planning Agent)
- **Kelompok:** 3
- **Kasus:** K03 – LAB-KIT
- **Mata Kuliah:** Sistem Cerdas
- **Universitas:** Universitas Sanata Dharma

### Anggota Kelompok

1. **Goretti Dara Kemiya** – Programmer dan Pengujian
2. **Widya Sekar Ayu Ningrum** – Dokumentasi dan Laporan
3. **Benedictus Alphonsius Putra Prasetya** – PPT dan Presentasi

## 2. Deskripsi Proyek

LAB-KIT merupakan mini project sistem cerdas yang dirancang untuk membantu merencanakan persiapan praktikum laboratorium berdasarkan kondisi fasilitas dan ketersediaan perlengkapan.

Sistem memeriksa kondisi otorisasi pengguna, ruangan, listrik, jaringan, display utama, display cadangan, dan ketersediaan kit praktikum.

Berdasarkan kondisi tersebut, sistem menentukan urutan tindakan yang dapat dilakukan sampai seluruh persyaratan persiapan praktikum terpenuhi.

Sistem juga memiliki fitur *replanning* untuk mencari rencana lanjutan ketika terjadi gangguan berdasarkan tindakan yang telah dilakukan dan kondisi fasilitas yang tersedia.

## 3. Tujuan Proyek

1. Membuat agen cerdas untuk membantu perencanaan persiapan praktikum.
2. Menerapkan konsep state, action, dan precondition.
3. Mengimplementasikan Add Effect dan Delete Effect.
4. Menggunakan metode STRIPS Planning dan Uniform-Cost Search (UCS).
5. Menentukan urutan tindakan berdasarkan total biaya paling rendah.
6. Menguji kemampuan sistem dalam menangani perubahan kondisi dan gangguan.
7. Memberikan penjelasan apabila rencana tidak dapat ditemukan.

## 4. Metode yang Digunakan

### A. STRIPS Planning

STRIPS digunakan untuk menggambarkan tindakan berdasarkan tiga komponen utama:

- **Precondition:** Syarat yang harus terpenuhi sebelum tindakan dilakukan.
- **Add Effect:** Kondisi baru yang ditambahkan setelah tindakan dilakukan.
- **Delete Effect:** Kondisi lama yang dihapus setelah tindakan dilakukan.

### B. Uniform-Cost Search (UCS)

Uniform-Cost Search merupakan algoritma pencarian yang digunakan untuk menemukan urutan tindakan dengan total biaya paling rendah.

Setiap tindakan memiliki biaya masing-masing. Sistem mengevaluasi kemungkinan urutan tindakan berdasarkan biaya kumulatif hingga menemukan rencana yang memenuhi seluruh kondisi tujuan.

## 5. Gambaran Cara Kerja Sistem

1. Pengguna memilih skenario pengujian atau memasukkan kondisi fasilitas secara manual.
2. Sistem memeriksa dan memvalidasi kelengkapan serta keabsahan input.
3. Sistem menentukan state awal.
4. Sistem memeriksa precondition setiap action.
5. Sistem menjalankan pencarian menggunakan Uniform-Cost Search.
6. Sistem menghasilkan urutan tindakan dan total biaya apabila rencana ditemukan.
7. Sistem menampilkan status akhir, yaitu READY atau NOT READY.
8. Apabila terjadi gangguan, sistem dapat menjalankan replanning untuk mencari rencana lanjutan.

## 6. Daftar Action

| No. | Action | Biaya |
|---|---|---:|
| 1 | OPEN_ROOM | 1 |
| 2 | POWER_ON | 1 |
| 3 | NET_ON | 1 |
| 4 | CONNECT_PRIMARY | 1 |
| 5 | CONNECT_BACKUP | 2 |
| 6 | PREPARE_KIT | 1 |
| 7 | DECLARE_READY | 1 |

### Keterangan Action

- **OPEN_ROOM:** Membuka ruangan laboratorium.
- **POWER_ON:** Menyalakan listrik.
- **NET_ON:** Mengaktifkan jaringan.
- **CONNECT_PRIMARY:** Menghubungkan display utama.
- **CONNECT_BACKUP:** Menghubungkan display cadangan sebagai alternatif.
- **PREPARE_KIT:** Menyiapkan kit praktikum.
- **DECLARE_READY:** Menyatakan seluruh persyaratan persiapan telah terpenuhi.

## 7. Dataset dan Skenario Pengujian

Dataset utama disimpan dalam file `data/dataset.json` dan berisi enam skenario awal.

| ID | Skenario | Expected Output |
|---|---|---|
| L1 | Semua fasilitas tersedia | PLAN_FOUND |
| L2 | Display utama rusak, display cadangan tersedia | PLAN_FOUND |
| L3 | Display utama dan cadangan tidak tersedia | NO_PLAN |
| L4 | Tidak memiliki otorisasi | NO_PLAN |
| L5 | Jaringan tidak tersedia | NO_PLAN |
| L6 | Kit praktikum tidak tersedia | NO_PLAN |

Selain enam skenario dataset, program dikembangkan dengan enam pengujian tambahan sehingga terdapat 12 pilihan pengujian pada menu program.

| No. | Skenario Pengujian | Expected Output |
|---|---|---|
| 1 | Semua fasilitas tersedia | READY |
| 2 | Display utama rusak, display cadangan tersedia | READY |
| 3 | Kedua display tidak tersedia | NOT READY |
| 4 | Tidak ada otorisasi | NOT READY |
| 5 | Jaringan tidak tersedia | NOT READY |
| 6 | Kit praktikum tidak tersedia | NOT READY |
| 7 | Input tidak lengkap | NOT READY |
| 8 | Input tidak valid | NOT READY |
| 9 | Replanning menggunakan display cadangan | READY |
| 10 | Replanning, kedua display tidak tersedia | NOT READY |
| 11 | T5 – Konflik beberapa kendala sekaligus | NOT READY |
| 12 | Input kondisi LAB-KIT secara manual | Mengikuti kondisi input |

Pada pengujian nomor 12, hasil bergantung pada kondisi yang dimasukkan pengguna. Jika seluruh fasilitas tersedia dan input valid, sistem menghasilkan READY. Jika terdapat fasilitas yang tidak tersedia, sistem dapat menghasilkan NOT READY beserta penjelasan penyebabnya.

## 8. Struktur Folder Proyek

Struktur folder implementasi program LAB-KIT adalah sebagai berikut:

```text
UAS_SISCER_K03/
│
├── main.py
├── README.md
├── .gitignore
│
├── data/
│   └── dataset.json
│
└── labkit/
    ├── __init__.py
    ├── actions.py
    ├── explanation.py
    ├── planner.py
    └── validation.py
```

### Keterangan File

| File/Folder | Fungsi |
|---|---|
| `main.py` | Program utama, menu pengujian, input manual, dan integrasi modul |
| `data/dataset.json` | Menyimpan enam skenario pengujian awal |
| `labkit/actions.py` | Mendefinisikan action, precondition, Add Effect, Delete Effect, dan biaya |
| `labkit/planner.py` | Mengimplementasikan state, goal, pencarian UCS, dan replanning |
| `labkit/validation.py` | Memeriksa kelengkapan dan validitas input |
| `labkit/explanation.py` | Memberikan penjelasan penyebab apabila rencana tidak ditemukan |
| `labkit/__init__.py` | Menandai folder labkit sebagai package Python |
| `README.md` | Dokumentasi dan petunjuk penggunaan proyek |

## 9. Pembagian Tugas Anggota Kelompok

Setiap anggota memiliki tanggung jawab utama yang berbeda. Seluruh anggota tetap bekerja sama dalam menyelesaikan dan mempersiapkan proyek.

### A. Goretti Dara Kemiya – Programmer dan Pengujian

Bertanggung jawab dalam pengembangan dan pengujian program, meliputi:

1. Membuat struktur folder dan file Python.
2. Membuat validasi input.
3. Membuat state awal dan state tujuan.
4. Membuat daftar action dan precondition.
5. Mengimplementasikan Add Effect dan Delete Effect.
6. Mengimplementasikan algoritma Forward UCS.
7. Membuat fitur replanning.
8. Mengintegrasikan seluruh kode program.
9. Memperbaiki kesalahan program berdasarkan hasil pengujian.
10. Menjalankan pengujian skenario 1–12.
11. Membandingkan expected output dengan actual output.
12. Mencatat hasil pengujian dan menyediakan bukti screenshot.

**Hasil pekerjaan:** Source code Python, program yang dapat dijalankan, hasil pengujian, dan bukti pengujian.

### B. Widya Sekar Ayu Ningrum – Dokumentasi dan Laporan

Bertanggung jawab dalam penyusunan dokumentasi proyek, meliputi:

1. Menyusun dan merevisi laporan proyek P15.
2. Menjelaskan metode STRIPS dan UCS.
3. Mendokumentasikan state, action, dan aturan sistem.
4. Membuat dan memperbarui README.md.
5. Menyusun System Card.
6. Menyusun Risk Register.
7. Mengumpulkan dan mengatur screenshot implementasi serta pengujian.
8. Menyusun log penggunaan AI dan kontribusi anggota.
9. Memperbarui hasil analisis berdasarkan pengujian terbaru.
10. Menyusun dokumentasi akhir proyek.

**Hasil pekerjaan:** Laporan PDF, README.md, System Card, Risk Register, dan dokumentasi proyek.

### C. Benedictus Alphonsius Putra Prasetya – PPT dan Presentasi

Bertanggung jawab dalam persiapan materi presentasi proyek, meliputi:

1. Menyusun materi presentasi berdasarkan hasil proyek.
2. Menjelaskan latar belakang dan tujuan LAB-KIT.
3. Menyajikan metode STRIPS Planning dan UCS.
4. Menjelaskan alur kerja sistem.
5. Menampilkan gambaran implementasi program.
6. Menyajikan hasil pengujian dan kesimpulan.
7. Mengatur tampilan dan susunan slide presentasi.
8. Mempersiapkan materi untuk presentasi kelompok.

**Hasil pekerjaan:** File PPT presentasi proyek LAB-KIT.

### Tabel Rincian Pekerjaan Kelompok

| No. | Rincian Pekerjaan | Goretti | Widya | Putra |
|---|---|:---:|:---:|:---:|
| 1 | Pembuatan struktur dan source code | ✓ | | |
| 2 | Implementasi STRIPS dan UCS | ✓ | | |
| 3 | Implementasi validasi dan replanning | ✓ | | |
| 4 | Integrasi dan perbaikan program | ✓ | | |
| 5 | Menjalankan 12 skenario pengujian | ✓ | | |
| 6 | Mencatat hasil dan bukti pengujian | ✓ | ✓ | |
| 7 | Penyusunan laporan proyek | | ✓ | |
| 8 | Penjelasan metode dan aturan sistem dalam laporan | ✓ | ✓ | |
| 9 | Penyusunan README.md | | ✓ | |
| 10 | Penyusunan System Card dan Risk Register | | ✓ | |
| 11 | Pengumpulan dan pengaturan dokumentasi | | ✓ | |
| 12 | Penyusunan log penggunaan AI dan kontribusi | | ✓ | |
| 13 | Pembuatan PPT presentasi | | | ✓ |
| 14 | Persiapan materi presentasi | ✓ | ✓ | ✓ |

Keterangan: Tanda centang menunjukkan penanggung jawab utama. Beberapa pekerjaan dilakukan melalui kerja sama antaranggota.

## 10. Pengujian Sistem

Pengujian dilakukan untuk memastikan program berjalan sesuai rancangan dan mampu menangani berbagai kondisi fasilitas laboratorium.

Kategori pengujian meliputi:

1. **Normal Test:** Menguji kondisi ketika seluruh fasilitas tersedia.
2. **Boundary Test:** Menguji kondisi batas, misalnya display utama tidak tersedia tetapi display cadangan tersedia.
3. **Invalid Input Test:** Menguji input dengan nilai yang tidak diperbolehkan.
4. **Missing Input Test:** Menguji input yang belum lengkap.
5. **Conflict Test:** Menguji beberapa kendala yang terjadi secara bersamaan.
6. **Replanning Test:** Menguji kemampuan sistem mencari rencana lanjutan ketika terjadi gangguan.
7. **Manual Input Test:** Menguji sistem menggunakan kondisi yang dimasukkan langsung oleh pengguna.

Setiap pengujian mencatat:

- ID pengujian.
- Skenario pengujian.
- Input.
- Expected output.
- Actual output.
- Status PASS/FAIL.
- Penjelasan hasil.

## 11. Risiko dan Keterbatasan

Beberapa risiko dan keterbatasan proyek LAB-KIT adalah:

1. Sistem menggunakan data simulasi dan belum terhubung dengan sensor laboratorium nyata.
2. Sistem tidak mengendalikan perangkat fisik secara langsung.
3. Kesalahan input dapat memengaruhi hasil perencanaan.
4. Sistem hanya memberikan rekomendasi berdasarkan aturan dan kondisi yang telah ditentukan.
5. Replanning mengikuti tindakan yang telah dilakukan dan kondisi yang dimasukkan ke sistem, sehingga belum mencakup seluruh kemungkinan perubahan fasilitas secara dinamis.
6. Keputusan akhir dan tindakan fisik tetap memerlukan pengawasan petugas laboratorium.

## 12. Cara Menjalankan Program

Pastikan Python sudah terpasang pada komputer.

### Langkah Menjalankan Program

1. Clone repository GitHub:

```bash
git clone https://github.com/kemiyagoretti-dara/UAS_SISCER_K03.git
```

2. Masuk ke folder proyek:

```bash
cd UAS_SISCER_K03
```

3. Buka folder proyek melalui VS Code atau terminal.
4. Pastikan seluruh file program sudah tersedia.
5. Jalankan perintah berikut:

```bash
python main.py
```

6. Pilih skenario pengujian melalui menu yang tersedia.
7. Untuk menguji kondisi sendiri, pilih menu input manual.
8. Perhatikan hasil perencanaan, total biaya, dan penjelasan yang ditampilkan sistem.

Program menggunakan modul Python standar sehingga tidak memerlukan instalasi library eksternal tambahan.

## 13. Repository GitHub

Source code dan dokumentasi proyek disimpan pada repository GitHub kelompok:

[UAS_SISCER_K03](https://github.com/kemiyagoretti-dara/UAS_SISCER_K03)

Repository tersebut digunakan sebagai tempat penyimpanan dan pengelolaan source code proyek LAB-KIT.

## 14. Kesimpulan

LAB-KIT merupakan penerapan sistem cerdas berbasis perencanaan tindakan untuk membantu persiapan praktikum laboratorium.

Dengan menggunakan STRIPS Planning dan Uniform-Cost Search, sistem dapat menentukan urutan tindakan berdasarkan kondisi fasilitas, precondition, serta biaya setiap tindakan.

Program dilengkapi dengan validasi input, penjelasan penyebab kegagalan perencanaan, pengujian berbagai skenario, dan fitur replanning.

Melalui implementasi dan pengujian tersebut, LAB-KIT diharapkan dapat memberikan hasil perencanaan yang terstruktur, dapat dijelaskan, serta tetap memperhatikan keterbatasan sistem dan kebutuhan pengawasan manusia.

---

**Mini Project Sistem Cerdas – K03 LAB-KIT**  
**Kelompok 4**  
**Universitas Sanata Dharma**
