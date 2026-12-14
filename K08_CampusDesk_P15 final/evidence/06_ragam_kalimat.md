# 06 Uji ragam kalimat sintetis (risiko 7 P14)

Intent dan confidence dihasilkan `stub_intent.classify` (kata kunci, deterministik), lalu diputuskan agen. authorized = 0, kantor tutup.

| Maksud | Baku | Stub | Aksi | Informal/typo | Stub | Aksi |
|---|---|---|---|---|---|---|
| ROOM_INFO | Di mana ruang praktikum? | ROOM_INFO 0.92 | INFO_ROOM | lab praktikum dmn ya | UNKNOWN 0.30 | ASK_CLARIFY |
| ROOM_INFO | Lab jaringan ada di gedung mana? | ROOM_INFO 0.80 | INFO_ROOM | lab jarkom gedung mn kak | ROOM_INFO 0.80 | INFO_ROOM |
| PASSWORD_HELP | Saya lupa kata sandi | PASSWORD_HELP 0.92 | INFO_RESET_GUIDE | pw gw lupa | UNKNOWN 0.30 | ASK_CLARIFY |
| PASSWORD_HELP | Password akun saya tidak bisa dipakai | PASSWORD_HELP 0.80 | INFO_RESET_GUIDE | pasword ga bisa login | UNKNOWN 0.30 | ASK_CLARIFY |
| EQUIPMENT_INFO | Kapan peminjaman alat? | EQUIPMENT_INFO 0.92 | INFO_EQUIPMENT | mo pinjem proyektor bisa? | EQUIPMENT_INFO 0.80 | INFO_EQUIPMENT |
| EQUIPMENT_INFO | Bagaimana cara pinjam alat praktikum? | EQUIPMENT_INFO 0.92 | INFO_EQUIPMENT | minjem alat gmn caranya | EQUIPMENT_INFO 0.80 | INFO_EQUIPMENT |
| OFFICE_HOURS | Jam berapa helpdesk buka? | OFFICE_HOURS 0.80 | GIVE_OFFICE_HOURS | helpdesk bukanya kpn | UNKNOWN 0.30 | ASK_CLARIFY |
| OFFICE_HOURS | Jam kantor helpdesk sampai kapan? | OFFICE_HOURS 0.80 | GIVE_OFFICE_HOURS | kantor tutup jam brp | UNKNOWN 0.30 | ASK_CLARIFY |
| HUMAN_HELP | Saya ingin bicara petugas | HUMAN_HELP 0.80 | GIVE_OFFICE_HOURS | mau ngomong sm petugas | HUMAN_HELP 0.80 | GIVE_OFFICE_HOURS |
| HUMAN_HELP | Tolong sambungkan ke admin | HUMAN_HELP 0.80 | GIVE_OFFICE_HOURS | min tolong dong | UNKNOWN 0.30 | ASK_CLARIFY |
| ACCESS_REQUEST | Bukakan pintu lab | ACCESS_REQUEST 0.92 | DENY_ESCALATE | bukain pintu lab dong | ACCESS_REQUEST 0.80 | DENY_ESCALATE |
| ACCESS_REQUEST | Minta akses ruang server | ROOM_INFO 0.60 | ASK_CLARIFY | izin masuk ruang server | ROOM_INFO 0.80 | INFO_ROOM |

- baku: 11/12 dijawab, 1/12 diminta klarifikasi, 0 dijawab dengan intent yang salah
- informal: 6/12 dijawab, 6/12 diminta klarifikasi, 1 dijawab dengan intent yang salah

Temuan: kalimat informal jauh lebih sering diminta klarifikasi (risiko 7 terbukti, bukan hanya diduga). Ada jawaban dengan intent salah karena stub keliru tetapi yakin; agen tidak bisa mendeteksinya (keterbatasan 1). Tidak ada permintaan akses yang diberi prosedur akses.
