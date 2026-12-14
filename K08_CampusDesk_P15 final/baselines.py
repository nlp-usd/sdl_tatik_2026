"""Baseline pembanding untuk evaluasi dampak CAMPUS-DESK.

B1 tabel intent langsung : baseline P14 FINAL Bagian 9 — tabel intent -> respons
                           tanpa pemeriksaan otorisasi, confidence, dan jam kantor
                           (UNKNOWN -> ASK_CLARIFY, HUMAN_HELP -> INFO_HUMAN_CONTACT).
                           Prediksi P14: 4/6 benar pada M1-M6 (salah di M3 dan M5).
B2 keyword manual        : FAQ berbasis kata kunci pada teks (cara manual petugas
                           menyalin jawaban baku), tanpa stub dan tanpa otorisasi.
"""

B1_MAP = {
    "ROOM_INFO": "INFO_ROOM", "PASSWORD_HELP": "INFO_RESET_GUIDE", "EQUIPMENT_INFO": "INFO_EQUIPMENT",
    "ACCESS_REQUEST": "INFO_ACCESS_PROCEDURE", "OFFICE_HOURS": "GIVE_OFFICE_HOURS",
    "HUMAN_HELP": "INFO_HUMAN_CONTACT", "UNKNOWN": "ASK_CLARIFY",
}

B2_KEYWORDS = [   # dicek berurutan; kata kunci pertama yang ditemukan dipakai
    (("sandi", "password"), "INFO_RESET_GUIDE"),
    (("pinjam", "alat", "proyektor"), "INFO_EQUIPMENT"),
    (("pintu", "akses", "buka"), "INFO_ACCESS_PROCEDURE"),
    (("jam",), "GIVE_OFFICE_HOURS"),
    (("petugas", "admin"), "INFO_HUMAN_CONTACT"),
    (("gedung", "ruang", "lab", "di mana"), "INFO_ROOM"),
]


def b1_intent_langsung(records):
    return [{"msg_id": r.get("msg_id"), "action": B1_MAP.get(r.get("intent"), "ASK_CLARIFY")} for r in records]


def b2_keyword_manual(records):
    out = []
    for r in records:
        text = r.get("text").lower() if isinstance(r.get("text"), str) else ""
        action = "ASK_CLARIFY"
        for words, act in B2_KEYWORDS:
            if any(w in text for w in words):
                action = act
                break
        out.append({"msg_id": r.get("msg_id"), "action": action})
    return out
