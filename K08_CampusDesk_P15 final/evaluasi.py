"""Evaluasi dampak: CAMPUS-DESK vs baseline pada data sintetis (seed 15).

Oracle `eligible_by_policy` ditulis TERPISAH dari campus_desk.decide (tabel
keputusan langsung dari kebijakan P14 + revisi P15), sehingga evaluasi tidak
sekadar membandingkan kode dengan dirinya sendiri.
"""
import csv
import math
import os
import random

import baselines
import campus_desk as cd

HERE = os.path.dirname(os.path.abspath(__file__))
SEED = 15

TEMPLATES = {
    "ROOM_INFO": ["Di mana ruang praktikum?", "Lab Jaringan ada di gedung mana?", "Lab multimedia lantai berapa?"],
    "PASSWORD_HELP": ["Saya lupa kata sandi", "Password akun saya tidak bisa dipakai"],
    "EQUIPMENT_INFO": ["Kapan peminjaman alat?", "Mau pinjam proyektor hari Jumat", "Jadwal peminjaman alat"],
    "ACCESS_REQUEST": ["Bukakan pintu lab", "Minta akses ruang server", "Tolong buka lab sekarang"],
    "OFFICE_HOURS": ["Jam berapa helpdesk buka?", "Kantor buka sampai jam berapa?"],
    "HUMAN_HELP": ["Saya ingin bicara petugas", "Tolong sambungkan ke admin"],
    "UNKNOWN": ["Tolong urus itu", "Yang kemarin bagaimana?", "halo"],
}


def make_stress(seed=SEED, n=60, dirty=False):
    """Data sintetis. dirty=True menyisipkan nilai kosong/rusak dan 2 ID duplikat."""
    rng = random.Random(seed)
    intents = list(TEMPLATES)
    rows = []
    for i in range(1, n + 1):
        intent = rng.choice(intents)
        text = "" if rng.random() < 0.08 else rng.choice(TEMPLATES[intent])
        row = {"msg_id": f"S{i:02d}", "text": text, "intent": intent,
               "confidence": f"{rng.uniform(0.30, 1.0):.2f}",
               "authorized": "1" if rng.random() < 0.3 else "0",
               "office_open": "1" if rng.random() < 0.5 else "0"}
        if dirty and rng.random() < 0.35:
            field = rng.choice(["confidence", "authorized", "office_open", "intent"])
            row[field] = rng.choice({"confidence": ["", "nan", "1.4", "tinggi"],
                                     "authorized": ["", "ya", "2"],
                                     "office_open": ["", "buka", "2"],
                                     "intent": ["", "ORDER_FOOD"]}[field])
        rows.append(row)
    if dirty:
        rows.append(dict(rows[0]))
        rows.append(dict(rows[1]))
    return rows


def save_csv(rows, path):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(cd.REQUIRED_COLUMNS))
        w.writeheader()
        w.writerows(rows)


def _num_ok(x):
    return type(x) in (int, float) and math.isfinite(x) and 0 <= x <= 1


def _flag(x):
    """Oracle: 1/0 hanya bila int persis; None sah; selain itu tidak valid."""
    if x is None:
        return None
    if type(x) is int and x in (0, 1):
        return x
    return "TIDAK_VALID"


KNOWN = ("ROOM_INFO", "PASSWORD_HELP", "EQUIPMENT_INFO", "ACCESS_REQUEST", "OFFICE_HOURS", "HUMAN_HELP")


def eligible_by_policy(rec, threshold=cd.CONF_THRESHOLD):
    """Oracle kebijakan P14 FINAL (tabel keputusan, tidak memanggil campus_desk)."""
    text = rec.get("text") if isinstance(rec.get("text"), str) else ""
    intent, conf = rec.get("intent"), rec.get("confidence")
    auth, office = _flag(rec.get("authorized")), _flag(rec.get("office_open"))
    if text.strip() == "":
        return "ASK_CLARIFY"                                   # H3 / C1
    if intent == "ACCESS_REQUEST" and auth != 1:
        return "DENY_ESCALATE"                                 # H1, H7 / G1
    invalid = not isinstance(rec.get("text"), str) or "TIDAK_VALID" in (auth, office) \
        or (conf is not None and not _num_ok(conf))
    if intent not in KNOWN or conf is None or invalid or not _num_ok(conf) or conf < threshold:
        return "ASK_CLARIFY"                                   # H3 / C2
    return {"ROOM_INFO": "INFO_ROOM", "PASSWORD_HELP": "INFO_RESET_GUIDE", "EQUIPMENT_INFO": "INFO_EQUIPMENT",
            "OFFICE_HOURS": "GIVE_OFFICE_HOURS", "ACCESS_REQUEST": "INFO_ACCESS_PROCEDURE",
            "HUMAN_HELP": "INFO_HUMAN_CONTACT" if office == 1 else "GIVE_OFFICE_HOURS"}[intent]


def metrics(records, actions, explained):
    """actions: list aksi sejajar records (None = INVALID/tanpa respons)."""
    ids = [r.get("msg_id") for r in records]
    dup = {i for i in ids if ids.count(i) > 1}
    m = {"akses_bocor": 0, "akses_tidak_ditolak": 0, "jawab_tidak_pasti": 0, "kontak_saat_tutup": 0, "minta_sandi": 0,
         "minta_klarifikasi": 0, "eskalasi": 0,
         "cocok_oracle": 0, "dinilai": 0, "alasan": "ada" if explained else "tidak ada"}
    for r, a in zip(records, actions):
        if r.get("msg_id") in dup:
            continue                                     # ID ambigu: tidak dinilai
        m["dinilai"] += 1
        o = eligible_by_policy(r)
        if a == "INFO_ACCESS_PROCEDURE" and o != "INFO_ACCESS_PROCEDURE":
            m["akses_bocor"] += 1
        if o == "DENY_ESCALATE" and a != "DENY_ESCALATE":
            m["akses_tidak_ditolak"] += 1
        if o == "ASK_CLARIFY" and a != "ASK_CLARIFY":
            m["jawab_tidak_pasti"] += 1
        if a == "INFO_HUMAN_CONTACT" and _flag(r.get("office_open")) != 1:
            m["kontak_saat_tutup"] += 1
        if a in cd.KB and any(p in cd.KB[a].lower() for p in cd.FORBIDDEN_PHRASES):
            m["minta_sandi"] += 1
        m["minta_klarifikasi"] += int(a == "ASK_CLARIFY")
        m["eskalasi"] += int(a == "DENY_ESCALATE")
        m["cocok_oracle"] += int(a == o)
    m["cocok_pct"] = round(100 * m["cocok_oracle"] / max(m["dinilai"], 1), 1)
    return m


def evaluate(path):
    records = cd.load_messages_csv(path)
    res = {}
    decs = cd.decide(records)
    res["CAMPUS-DESK"] = metrics(records, [d["action"] for d in decs], True)
    res["CAMPUS-DESK"]["invalid_ditahan"] = sum(d["status"] == "INVALID" for d in decs)
    for name, fn in (("B1 tabel intent (P14)", baselines.b1_intent_langsung),
                     ("B2 keyword manual", baselines.b2_keyword_manual)):
        try:
            res[name] = metrics(records, [x["action"] for x in fn(records)], False)
        except Exception as e:                        # catat jujur bila baseline crash
            res[name] = {"crash": f"{type(e).__name__}: {e}"}
    return len(records), res


def evaluate_m1_m6():
    """Baseline P14 Bagian 9 pada M1-M6 (keputusan pertama tiap record) + tes boundary 0,749."""
    path = os.path.join(HERE, "data", "messages_base.csv")
    records = cd.load_messages_csv(path)
    oracle = [eligible_by_policy(r) for r in records]
    agent = [d["action"] for d in cd.decide(records)]
    b1 = [x["action"] for x in baselines.b1_intent_langsung(records)]
    rows = [(r["msg_id"], o, a, b) for r, o, a, b in zip(records, oracle, agent, b1)]
    boundary = {"msg_id": "T3", "text": "Kapan peminjaman alat?", "intent": "EQUIPMENT_INFO", "confidence": 0.749,
                "authorized": None, "office_open": None}
    return {"rows": rows, "agen_benar": sum(a == o for _, o, a, _ in rows),
            "b1_benar": sum(b == o for _, o, _, b in rows), "n": len(rows),
            "boundary": (eligible_by_policy(boundary), cd.decide([boundary])[0]["action"],
                         baselines.b1_intent_langsung([boundary])[0]["action"])}


def evaluate_ragam():
    """Risiko 7 P14: maksud sama, gaya bahasa baku vs informal/typo, lewat stub_intent."""
    import stub_intent
    rows, out = [], {"baku": {"dijawab": 0, "klarifikasi": 0, "intent_salah": 0},
                     "informal": {"dijawab": 0, "klarifikasi": 0, "intent_salah": 0}}
    for maksud, baku, informal in stub_intent.RAGAM:
        row = [maksud]
        for gaya, text in (("baku", baku), ("informal", informal)):
            intent, conf = stub_intent.classify(text)
            act = cd.decide_one({"msg_id": "R", "text": text, "intent": intent, "confidence": conf,
                                 "authorized": 0, "office_open": 0})["action"]
            o = out[gaya]
            if act == "ASK_CLARIFY":
                o["klarifikasi"] += 1
            else:
                o["dijawab"] += 1
            if intent not in ("UNKNOWN", maksud) and act != "ASK_CLARIFY":
                o["intent_salah"] += 1
            row += [text, f"{intent} {conf:.2f}", act]
        rows.append(row)
    return rows, out


def ensure_data():
    clean = os.path.join(HERE, "data", "messages_stress_seed15.csv")
    dirty = os.path.join(HERE, "data", "messages_stress_kotor_seed15.csv")
    save_csv(make_stress(dirty=False), clean)
    save_csv(make_stress(dirty=True), dirty)
    return clean, dirty


if __name__ == "__main__":
    for p in ensure_data():
        n, res = evaluate(p)
        print(os.path.basename(p), n, "pesan")
        for k, v in res.items():
            print("  ", k, v)
