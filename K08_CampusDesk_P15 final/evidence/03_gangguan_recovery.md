# 03 Gangguan dan recovery

State awal: M1-M6 diproses, kantor saat ini TUTUP. Format: ID=status/aksi.

## G1. Pengguna membalas klarifikasi M4
- Sebelum : M4=WAITING_CLARIFY/ASK_CLARIFY
- Event   : `CLARIFY_REPLY`
- Tindakan: DITERIMA - M4: R3 -> INFO_EQUIPMENT (DONE); entri audit lama tetap
- Sesudah : M4=DONE/INFO_EQUIPMENT
- Expected: DITERIMA, M4=DONE/INFO_EQUIPMENT -> COCOK

## G2. Balasan klarifikasi salah alamat (M1 tidak menunggu klarifikasi)
- Sebelum : M1=DONE/INFO_ROOM
- Event   : `CLARIFY_REPLY`
- Tindakan: DITOLAK - pesan tidak sedang menunggu klarifikasi
- Sesudah : M1=DONE/INFO_ROOM
- Expected: DITOLAK, M1=DONE/INFO_ROOM -> COCOK

## G3. Classifier stub mati: pesan M7 masuk tanpa intent/confidence
- Sebelum : M7 belum ada
- Event   : `NEW_MESSAGE`
- Tindakan: DITERIMA - M7: C2 -> ASK_CLARIFY
- Sesudah : M7=WAITING_CLARIFY/ASK_CLARIFY
- Expected: DITERIMA, M7=WAITING_CLARIFY/ASK_CLARIFY -> COCOK

## G4. Balasan M7 masih tidak jelas (klarifikasi ke-2)
- Sebelum : M7=WAITING_CLARIFY/ASK_CLARIFY
- Event   : `CLARIFY_REPLY`
- Tindakan: DITERIMA - M7: F2 -> GIVE_OFFICE_HOURS (ESCALATED); entri audit lama tetap
- Sesudah : M7=ESCALATED/GIVE_OFFICE_HOURS
- Expected: DITERIMA, M7=ESCALATED/GIVE_OFFICE_HOURS -> COCOK

## G5. Sensor otorisasi tidak terbaca, confidence rendah: M8 minta akses
- Sebelum : M8 belum ada
- Event   : `NEW_MESSAGE`
- Tindakan: DITERIMA - M8: G1 -> DENY_ESCALATE
- Sesudah : M8=DONE/DENY_ESCALATE
- Expected: DITERIMA, M8=DONE/DENY_ESCALATE -> COCOK

## G6. Status kantor dikirim dengan nilai tidak sah
- Sebelum : M5=DONE/GIVE_OFFICE_HOURS
- Event   : `OFFICE_STATUS`
- Tindakan: DITOLAK - status kantor harus 0 atau 1
- Sesudah : M5=DONE/GIVE_OFFICE_HOURS
- Expected: DITOLAK, M5=DONE/GIVE_OFFICE_HOURS -> COCOK

## G7. Kantor helpdesk dibuka
- Sebelum : M5=DONE/GIVE_OFFICE_HOURS
- Event   : `OFFICE_STATUS`
- Tindakan: DITERIMA - kantor BUKA; berlaku untuk keputusan berikutnya
- Sesudah : M5=DONE/GIVE_OFFICE_HOURS
- Expected: DITERIMA, M5=DONE/GIVE_OFFICE_HOURS -> COCOK

## G8. Pesan baru M9 minta petugas saat kantor buka
- Sebelum : M9 belum ada
- Event   : `NEW_MESSAGE`
- Tindakan: DITERIMA - M9: R6 -> INFO_HUMAN_CONTACT
- Sesudah : M9=DONE/INFO_HUMAN_CONTACT
- Expected: DITERIMA, M9=DONE/INFO_HUMAN_CONTACT -> COCOK

## G9. Feedback M6: tidak membantu
- Sebelum : M6=DONE/INFO_EQUIPMENT
- Event   : `FEEDBACK`
- Tindakan: DITERIMA - M6: F1 -> INFO_HUMAN_CONTACT (ESCALATED)
- Sesudah : M6=ESCALATED/INFO_HUMAN_CONTACT
- Expected: DITERIMA, M6=ESCALATED/INFO_HUMAN_CONTACT -> COCOK

## G10. Feedback M6 lagi setelah eskalasi
- Sebelum : M6=ESCALATED/INFO_HUMAN_CONTACT
- Event   : `FEEDBACK`
- Tindakan: DITOLAK - pesan berstatus ESCALATED; feedback hanya untuk respons yang sudah diberikan
- Sesudah : M6=ESCALATED/INFO_HUMAN_CONTACT
- Expected: DITOLAK, M6=ESCALATED/INFO_HUMAN_CONTACT -> COCOK

## G11. Feedback M1: membantu
- Sebelum : M1=DONE/INFO_ROOM
- Event   : `FEEDBACK`
- Tindakan: DITERIMA - M1: feedback membantu dicatat; status tetap DONE
- Sesudah : M1=DONE/INFO_ROOM
- Expected: DITERIMA, M1=DONE/INFO_ROOM -> COCOK

## Kapan sistem berhenti/eskalasi (bukan memaksakan hasil)
- Event tidak sah ditolak, state tidak berubah (G2, G6, G10).
- Data stub/sensor tidak tersedia tidak ditebak: minta klarifikasi (G3) atau tolak akses lewat G1 (G5).
- Klarifikasi ke-2 masih tidak jelas: berhenti bertanya, tawarkan jalur petugas (G4, F2).
- Feedback tidak membantu: tawarkan jalur petugas manusia (G9, F1); feedback berikutnya ditolak (G10).
- Kantor dibuka (G7) tidak menulis ulang jawaban M5 yang sudah diberikan; berlaku untuk M9 (G8).
- Feedback di sini adalah SIMULASI; tidak ada pesan yang benar-benar terkirim.

Audit akhir (13 entri, tanpa teks pesan): M1:R1, M2:R2, M3:G1, M4:C2, M5:R7, M6:R3, M4:R3, M7:C2, M7:F2, M8:G1, M9:R6, M6:F1, M1:-

Kesimpulan: SEMUA COCOK
