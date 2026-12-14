# SYSTEM CARD – LAB-KIT

## 1. Identitas Sistem
- Nama Sistem: LAB-KIT (Sistem Perencanaan Persiapan Praktikum)
- Jenis Sistem: Prototype Sistem Cerdas Berbasis Perencanaan
- Bahasa Pemrograman: Python
- Metode: STRIPS dan Uniform Cost Search (UCS)
- Tujuan: Membantu menentukan rencana persiapan laboratorium berdasarkan kondisi fasilitas yang tersedia.

## 2. Tujuan dan Fungsi Sistem
LAB-KIT dirancang untuk memeriksa kondisi fasilitas laboratorium dan menghasilkan urutan tindakan persiapan yang memenuhi persyaratan. Sistem menentukan status READY atau NOT READY, menghitung total biaya rencana, serta menjelaskan alasan keberhasilan atau kegagalan perencanaan.

## 3. Input dan Output

### Input
- authorized: Status otorisasi.
- primary_display_ok: Kondisi layar utama.
- backup_display_ok: Kondisi layar cadangan.
- network_ok: Kondisi jaringan.
- kit_available: Ketersediaan kit praktikum.

Setiap input menggunakan nilai 0 atau 1.

### Output
- Status READY atau NOT READY.
- Urutan tindakan yang direncanakan.
- Total biaya perencanaan.
- Penjelasan setiap tindakan atau penyebab tidak ditemukannya rencana.

## 4. Mekanisme Kecerdasan
Sistem menggunakan representasi aksi STRIPS yang terdiri dari precondition, add effect, dan delete effect. Algoritma Uniform Cost Search (UCS) digunakan untuk mencari rencana dengan total biaya paling rendah berdasarkan aksi yang tersedia dan kondisi state.

## 5. Risiko dan Pengendalian
- Input tidak valid ditangani melalui validasi nilai dan kelengkapan input.
- Perubahan kondisi fasilitas mengharuskan pemeriksaan ulang terhadap hasil perencanaan.
- Status READY hanya menunjukkan bahwa persyaratan dalam model terpenuhi, bukan jaminan bahwa laboratorium fisik telah siap.
- Keputusan akhir dan pemeriksaan fasilitas tetap menjadi tanggung jawab petugas.

## 6. Batasan Sistem
1. Kondisi fasilitas berasal dari input pengguna atau dataset sintetis, bukan sensor fisik.
2. Replanning masih terbatas pada skenario gangguan yang disimulasikan.
3. Sistem menghasilkan rencana logis dan belum mengendalikan perangkat laboratorium secara langsung.

## 7. Penggunaan yang Bertanggung Jawab
LAB-KIT digunakan sebagai alat bantu perencanaan dan simulasi. Hasil sistem tidak boleh dianggap sebagai pengganti pemeriksaan fasilitas secara langsung oleh petugas laboratorium.
