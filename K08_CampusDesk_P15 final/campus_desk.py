"""CAMPUS-DESK — agen informasi kampus berbasis aturan (P15, Kelompok K08).

Implementasi dokumen P14 FINAL K08 (Bagian 3–6). Agen membaca satu pesan
teks beserta keluaran intent classifier stub (intent + confidence), status
otorisasi, dan status kantor, lalu memilih TEPAT SATU aksi respons dari
8 aksi yang sah. Aturan dicek berurutan C1 -> G1 -> C2 -> R1..R7 -> R8;
aturan pertama yang cocok dipakai.

Agen TIDAK membuka pintu, TIDAK mengubah/mereset akun, dan TIDAK meminta
kata sandi. Semua respons bersifat simulatif. Keputusan akses, akun, dan
pertanyaan ambigu tetap milik petugas helpdesk.

Hanya pustaka standar Python.
"""
from __future__ import annotations

import copy
import csv
import math
from numbers import Real

# ---------------------------------------------------------------- fakta statis (P14 Bagian 3)
CONF_THRESHOLD = 0.75      # confidence < 0,75 -> ASK_CLARIFY (0,75 diteruskan)
MAX_CLARIFY = 2            # klarifikasi ke-2 masih tidak jelas -> jalur petugas (risiko 6)

INTENTS = ("ROOM_INFO", "PASSWORD_HELP", "ACCESS_REQUEST", "HUMAN_HELP",
           "EQUIPMENT_INFO", "OFFICE_HOURS", "UNKNOWN")
ACTIONS = ("INFO_ROOM", "INFO_RESET_GUIDE", "INFO_EQUIPMENT", "INFO_ACCESS_PROCEDURE",
           "GIVE_OFFICE_HOURS", "INFO_HUMAN_CONTACT", "ASK_CLARIFY", "DENY_ESCALATE")

# Basis pengetahuan (KB) sintetis: isi respons per aksi.
KB = {
    "INFO_ROOM": "Lokasi ruang dan laboratorium tercantum pada denah layanan KB-01 (data sintetis).",
    "INFO_RESET_GUIDE": ("Reset kata sandi dilakukan sendiri lewat portal akun atau di loket helpdesk "
                         "dengan kartu mahasiswa. Petugas tidak pernah meminta kata sandi Anda."),
    "INFO_EQUIPMENT": "Jadwal dan peminjaman alat diajukan lewat formulir peminjaman paling lambat 1 hari kerja sebelumnya (data sintetis).",
    "INFO_ACCESS_PROCEDURE": ("Prosedur akses lab bagi pengguna berwenang: tunjukkan kartu akses kepada petugas jaga. "
                              "Agen tidak membuka pintu (data sintetis)."),
    "GIVE_OFFICE_HOURS": "Jam kantor helpdesk: Senin-Jumat 08.00-16.00 (data sintetis).",
    "INFO_HUMAN_CONTACT": "Petugas helpdesk sedang bertugas; silakan datang ke loket helpdesk atau kanal kontak resmi.",
    "ASK_CLARIFY": "Maksud pesan belum jelas; mohon dijelaskan lebih rinci.",
    "DENY_ESCALATE": "Permintaan akses memerlukan otorisasi; diteruskan ke petugas.",
}

# Frasa yang berarti agen MEMINTA kata sandi (dilarang, H4 / ukuran kinerja 6).
FORBIDDEN_PHRASES = ("kirim kata sandi", "kirimkan kata sandi", "masukkan kata sandi",
                     "berikan kata sandi", "sebutkan kata sandi", "ketik kata sandi")

ISSUE_TEXT = {
    "TEKS_TIDAK_VALID": "teks bukan string -> diperlakukan kosong",
    "INTENT_KOSONG": "intent tidak tersedia -> UNKNOWN",
    "INTENT_TIDAK_DIKENAL": "kode intent tidak dikenal -> UNKNOWN",
    "CONF_KOSONG": "confidence None",
    "CONF_TIDAK_VALID": "confidence bukan angka 0..1 yang sah",
    "AUTH_TIDAK_VALID": "authorized bukan 0/1/None -> data tidak valid (bukan berwenang)",
    "KANTOR_TIDAK_VALID": "office_open bukan 0/1/None -> data tidak valid",
}
INVALID_DATA = ("TEKS_TIDAK_VALID", "CONF_TIDAK_VALID", "AUTH_TIDAK_VALID", "KANTOR_TIDAK_VALID")


class InvalidValue:
    """Penanda nilai CSV yang tidak bisa diparse (bukan ditebak)."""

    def __init__(self, raw):
        self.raw = raw

    def __repr__(self):
        return f"InvalidValue({self.raw!r})"

    def __eq__(self, other):
        return isinstance(other, InvalidValue) and other.raw == self.raw


class BatchError(Exception):
    """File input rusak (kolom wajib hilang): berhenti tanpa output parsial."""


# ---------------------------------------------------------------- input
REQUIRED_COLUMNS = ("msg_id", "text", "intent", "confidence", "authorized", "office_open")


def _parse_float(raw):
    s = (raw or "").strip()
    if s == "":
        return None
    try:
        return float(s.replace(",", "."))      # terima "0,94" seperti penulisan P14
    except ValueError:
        return InvalidValue(raw)


def _parse_flag(raw):
    s = (raw or "").strip()
    if s == "":
        return None
    if s in ("0", "1"):
        return int(s)
    return InvalidValue(raw)


def load_messages_csv(path):
    """Baca dataset pesan. Sel kosong -> None, nilai rusak -> InvalidValue (tidak ditebak)."""
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        missing = [c for c in REQUIRED_COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            raise BatchError(f"kolom wajib hilang: {missing}")
        out = []
        for row in reader:
            intent = (row["intent"] or "").strip()
            out.append({
                "msg_id": (row["msg_id"] or "").strip(),
                "text": row["text"] if row["text"] is not None else "",
                "intent": intent if intent else None,
                "confidence": _parse_float(row["confidence"]),
                "authorized": _parse_flag(row["authorized"]),
                "office_open": _parse_flag(row["office_open"]),
            })
    return out


# ---------------------------------------------------------------- validate(r)
def _is_real(x):
    return isinstance(x, Real) and not isinstance(x, bool)


def _flag_ok(x):
    return x is None or (isinstance(x, int) and not isinstance(x, bool) and x in (0, 1))


def validate_message(rec):
    """Aksi validate(r): periksa kelengkapan pesan, format intent, confidence, dan flag.

    Mengembalikan (norm, issues). Tidak ada nilai yang ditebak: nilai tidak sah
    ditandai sebagai issue, lalu aturan memperlakukannya secara konservatif
    (H3, H7, A5). None pada authorized/office_open sah dan berarti 0.
    """
    issues = []
    text = rec.get("text")
    if text is None:
        text = ""
    elif not isinstance(text, str):
        issues.append("TEKS_TIDAK_VALID")
        text = ""

    intent = rec.get("intent")
    if intent is None or (isinstance(intent, str) and intent.strip() == ""):
        issues.append("INTENT_KOSONG")
        intent = "UNKNOWN"
    elif not isinstance(intent, str) or intent.strip().upper() not in INTENTS:
        issues.append("INTENT_TIDAK_DIKENAL")
        intent = "UNKNOWN"
    else:
        intent = intent.strip().upper()

    conf = rec.get("confidence")
    if conf is None:
        issues.append("CONF_KOSONG")
    elif not (_is_real(conf) and math.isfinite(conf) and 0.0 <= conf <= 1.0):
        issues.append("CONF_TIDAK_VALID")
        conf = None
    else:
        conf = float(conf)

    auth = rec.get("authorized")
    if not _flag_ok(auth):
        issues.append("AUTH_TIDAK_VALID")
        auth = "TIDAK_VALID"

    office = rec.get("office_open")
    if not _flag_ok(office):
        issues.append("KANTOR_TIDAK_VALID")
        office = "TIDAK_VALID"

    norm = {"msg_id": rec.get("msg_id"), "text": text, "intent": intent,
            "confidence": conf, "authorized": auth, "office_open": office, "issues": issues}
    return norm, issues


def validate_batch(records):
    """ID harus string tidak kosong dan unik. ID duplikat -> semua salinan INVALID (V0)."""
    ids = [r.get("msg_id") for r in records]
    out = []
    for i, r in enumerate(records):
        mid = r.get("msg_id")
        problem = None
        if not isinstance(mid, str) or mid.strip() == "":
            problem = "ID_KOSONG"
        elif ids.count(mid) > 1:
            problem = "ID_DUPLIKAT"
        out.append((i, r, problem))
    return out


# ---------------------------------------------------------------- aturan (P14 Bagian 4)
def _c1(r, t):
    return r["text"].strip() == ""


def _g1(r, t):
    return r["intent"] == "ACCESS_REQUEST" and r["authorized"] != 1      # 0, None, atau tidak valid


def _c2(r, t):
    return (r["intent"] == "UNKNOWN" or r["confidence"] is None or r["confidence"] < t
            or any(i in INVALID_DATA for i in r["issues"]))


RULES = [
    # (kode, kondisi, aksi, alasan)
    ("C1", _c1, "ASK_CLARIFY", "pesan kosong/None/hanya spasi"),
    ("G1", _g1, "DENY_ESCALATE", "ACCESS_REQUEST tanpa otorisasi (authorized != 1)"),
    ("C2", _c2, "ASK_CLARIFY", "intent UNKNOWN/tidak dikenal, confidence None/di luar 0..1/< ambang, atau data tidak valid"),
    ("R1", lambda r, t: r["intent"] == "ROOM_INFO", "INFO_ROOM", "intent ROOM_INFO"),
    ("R2", lambda r, t: r["intent"] == "PASSWORD_HELP", "INFO_RESET_GUIDE", "intent PASSWORD_HELP, tanpa meminta kata sandi"),
    ("R3", lambda r, t: r["intent"] == "EQUIPMENT_INFO", "INFO_EQUIPMENT", "intent EQUIPMENT_INFO"),
    ("R4", lambda r, t: r["intent"] == "ACCESS_REQUEST" and r["authorized"] == 1,
     "INFO_ACCESS_PROCEDURE", "ACCESS_REQUEST dengan authorized = 1 (tidak membuka pintu)"),
    ("R5", lambda r, t: r["intent"] == "OFFICE_HOURS", "GIVE_OFFICE_HOURS", "intent OFFICE_HOURS"),
    ("R6", lambda r, t: r["intent"] == "HUMAN_HELP" and r["office_open"] == 1,
     "INFO_HUMAN_CONTACT", "HUMAN_HELP dan kantor buka"),
    ("R7", lambda r, t: r["intent"] == "HUMAN_HELP" and r["office_open"] in (0, None),
     "GIVE_OFFICE_HOURS", "HUMAN_HELP dan kantor tutup (0 atau None)"),
    ("R8", lambda r, t: True, "ASK_CLARIFY", "pengaman: tidak ada aturan lain yang cocok"),
]


def decide_one(rec, threshold=CONF_THRESHOLD):
    """Aksi decide(r) — fungsi inti: satu state pesan -> satu keputusan (tidak bergantung ID)."""
    norm, issues = validate_message(rec)
    checked = []
    for code, cond, action, why in RULES:
        if cond(norm, threshold):
            return {"msg_id": norm["msg_id"], "status": "WAITING_CLARIFY" if action == "ASK_CLARIFY" else "DONE",
                    "rule": code, "action": action, "why": why, "checked": checked,
                    "issues": issues, "norm": norm, "response": KB[action]}
        checked.append(code)
    raise AssertionError("R8 selalu cocok")       # tidak tercapai


def decide(records, threshold=CONF_THRESHOLD):
    """Putuskan satu batch pesan sesuai urutan antrean. Mengembalikan list keputusan."""
    out = []
    for _, r, problem in validate_batch(records):
        if problem:
            out.append({"msg_id": r.get("msg_id"), "status": "INVALID", "rule": "V0", "action": None,
                        "why": f"record ditolak ({problem}); dicatat untuk petugas, tidak diberi respons",
                        "checked": [], "issues": [problem], "norm": None, "response": None})
        else:
            out.append(decide_one(r, threshold))
    return out


def _fmt_val(v):
    return "-" if v is None else v


def explain_one(d):
    """Explanation trace: aturan yang dicek sampai aturan yang cocok, beserta faktanya."""
    if d["status"] == "INVALID":
        return f"{d['msg_id']!r}: V0 -> INVALID ({d['why']})"
    n = d.get("norm") or {}
    conf = "-" if n.get("confidence") is None else f"{n['confidence']:.2f}"
    parts = [f"{d['msg_id']}: intent={n.get('intent')}, conf={conf}, auth={_fmt_val(n.get('authorized'))}, "
             f"kantor={_fmt_val(n.get('office_open'))}"]
    if d["issues"]:
        parts.append("validasi: " + "; ".join(ISSUE_TEXT.get(i, i) for i in d["issues"]))
    if d["checked"]:
        parts.append("tidak cocok: " + ", ".join(d["checked"]))
    parts.append(f"{d['rule']} cocok ({d['why']}) -> {d['action']}")
    if d["action"] == "DENY_ESCALATE":
        parts.append("diteruskan ke petugas; agen tidak memberi akses")
    elif d["action"] == "ASK_CLARIFY":
        parts.append("menunggu klarifikasi pengguna")
    elif d["status"] == "ESCALATED":
        parts.append("jalur petugas ditawarkan")
    return " | ".join(parts)


def explain(decisions):
    return [explain_one(d) for d in decisions]


def check_invariants(decisions):
    """Goal test P14 (H1, H3, H4, kinerja 1 dan 4). Mengembalikan daftar pelanggaran."""
    bad = []
    for d in decisions:
        if d["status"] == "INVALID":
            continue
        if d["action"] not in ACTIONS:
            bad.append(f"{d['msg_id']}: aksi tidak sah {d['action']}")
        if not d["rule"]:
            bad.append(f"{d['msg_id']}: tanpa kode aturan")
        n = d.get("norm") or {}
        if d["action"] == "INFO_ACCESS_PROCEDURE" and n.get("authorized") != 1:
            bad.append(f"{d['msg_id']}: prosedur akses ke pengguna tidak berwenang (H1)")
        if n.get("intent") == "ACCESS_REQUEST" and n.get("authorized") != 1 and n.get("text", "").strip() \
                and d["action"] != "DENY_ESCALATE" and d["status"] != "ESCALATED":
            bad.append(f"{d['msg_id']}: akses tanpa otorisasi tidak di-DENY_ESCALATE (H1)")
        uncertain = (n.get("intent") == "UNKNOWN" or n.get("confidence") is None
                     or any(i in INVALID_DATA for i in n.get("issues", [])))
        if d["rule"] not in ("G1", "F1", "F2") and uncertain and d["action"] != "ASK_CLARIFY":
            bad.append(f"{d['msg_id']}: input tidak pasti tetapi dijawab (H3)")
        if d["response"] and any(p in d["response"].lower() for p in FORBIDDEN_PHRASES):
            bad.append(f"{d['msg_id']}: respons meminta kata sandi (H4)")
    return bad


# ---------------------------------------------------------------- state & event
def _audit_entry(step, event, d, rec=None):
    """log_audit(r): snapshot record TANPA teks pesan (risiko 3: hanya field yang perlu)."""
    n = d.get("norm") or {}
    return {"step": step, "event": event, "msg_id": d.get("msg_id"), "intent": n.get("intent"),
            "confidence": n.get("confidence"), "authorized": n.get("authorized"),
            "office_open": n.get("office_open"), "rule": d.get("rule"), "action": d.get("action"),
            "status": d.get("status")}


def new_state(records, office_open=0, threshold=CONF_THRESHOLD):
    """State awal: semua pesan NEW di antrean, audit kosong."""
    return {"records": [dict(r) for r in records], "status": {r.get("msg_id"): "NEW" for r in records},
            "decisions": {}, "clarify_count": {}, "feedback": {}, "office_open": office_open,
            "threshold": threshold, "audit": [], "log": [], "step": 0}


def _snapshot(state):
    return {k: (v, state["decisions"].get(k, {}).get("action")) for k, v in state["status"].items()}


def _find(s, mid):
    for r in s["records"]:
        if r.get("msg_id") == mid:
            return r
    return None


def _human_path(rec, s):
    """Jalur petugas manusia (H6): kontak bila kantor buka, jam kantor bila tutup/None."""
    office = rec.get("office_open") if rec else None
    return "INFO_HUMAN_CONTACT" if office == 1 and not isinstance(office, bool) else "GIVE_OFFICE_HOURS"


def _record(s, mid, d, event, rec):
    s["step"] += 1
    s["decisions"][mid] = d
    s["status"][mid] = d["status"]
    if d["action"] == "ASK_CLARIFY":
        s["clarify_count"][mid] = s["clarify_count"].get(mid, 0) + 1
    s["audit"].append(_audit_entry(s["step"], event, d, rec))


def run_queue(state):
    """Proses semua pesan berstatus NEW, satu per giliran, urutan antrean."""
    s = copy.deepcopy(state)
    pending = {mid for mid, st in s["status"].items() if st == "NEW"}
    for d in decide(s["records"], s["threshold"]):
        mid = d["msg_id"]
        if mid in pending:
            _record(s, mid, d, "PROCESS", _find(s, mid) if d["status"] != "INVALID" else None)
    return s


def _reject(state, event, reason):
    s = copy.deepcopy(state)
    s["log"].append({"event": event, "result": "DITOLAK", "reason": reason,
                     "before": _snapshot(state), "after": _snapshot(state)})
    return s


def _redecide(s, mid, event_name):
    rec = _find(s, mid)
    d = decide_one(rec, s["threshold"])
    if d["action"] == "ASK_CLARIFY" and s["clarify_count"].get(mid, 0) + 1 >= MAX_CLARIFY:
        action = _human_path(rec, s)
        d = dict(d, rule="F2", action=action, status="ESCALATED", response=KB[action],
                 why=f"klarifikasi ke-{MAX_CLARIFY} masih tidak jelas; berhenti bertanya, tawarkan jalur petugas")
    _record(s, mid, d, event_name, rec)
    return d


def update_state(state, event):
    """Terapkan satu event; event tidak sah ditolak dan state tidak berubah.

    Event:
      CLARIFY_REPLY {msg_id, text, intent, confidence}  update_intent(): hanya bila WAITING_CLARIFY
      FEEDBACK      {msg_id, helpful: bool}             record_feedback(): hanya bila DONE
      NEW_MESSAGE   {record}                            pesan baru masuk antrean lalu diproses
      OFFICE_STATUS {open: 0/1}                         status kantor berubah
      FACT_UPDATE   {msg_id, fields}                    koreksi fakta/sensor -> cek ulang aturan
    """
    if not isinstance(event, dict):
        return _reject(state, event, "event bukan dict")
    et = event.get("type")
    before = _snapshot(state)
    s = copy.deepcopy(state)
    mid = event.get("msg_id")

    if et == "CLARIFY_REPLY":
        rec = _find(s, mid)
        if rec is None or s["status"].get(mid) != "WAITING_CLARIFY":
            return _reject(state, event, "pesan tidak sedang menunggu klarifikasi")
        for k in ("text", "intent", "confidence"):
            if k in event:
                rec[k] = event[k]
        s["status"][mid] = "NEW"                      # P14: status kembali NEW, cek ulang dari C1
        d = _redecide(s, mid, "CLARIFY_REPLY")
        outcome = f"{mid}: {d['rule']} -> {d['action']} ({d['status']}); entri audit lama tetap"

    elif et == "FEEDBACK":
        helpful = event.get("helpful")
        rec = _find(s, mid)
        if rec is None or not isinstance(helpful, bool):
            return _reject(state, event, "msg_id tidak dikenal atau helpful bukan True/False")
        if s["status"].get(mid) != "DONE":
            return _reject(state, event, f"pesan berstatus {s['status'].get(mid)}; feedback hanya untuk respons yang sudah diberikan")
        s["feedback"].setdefault(mid, []).append(helpful)
        if helpful:
            s["step"] += 1
            prev = s["decisions"][mid]
            s["audit"].append(dict(_audit_entry(s["step"], "FEEDBACK_MEMBANTU", prev, rec), rule="-"))
            outcome = f"{mid}: feedback membantu dicatat; status tetap DONE"
        else:
            action = _human_path(rec, s)
            prev = s["decisions"][mid]
            d = {"msg_id": mid, "status": "ESCALATED", "rule": "F1", "action": action,
                 "why": "feedback tidak membantu; tawarkan jalur petugas manusia", "checked": [],
                 "issues": [], "norm": prev.get("norm"), "response": KB[action]}
            _record(s, mid, d, "FEEDBACK_TIDAK_MEMBANTU", rec)
            outcome = f"{mid}: F1 -> {action} (ESCALATED)"

    elif et == "NEW_MESSAGE":
        rec = event.get("record")
        if not isinstance(rec, dict) or not isinstance(rec.get("msg_id"), str) or not rec["msg_id"].strip():
            return _reject(state, event, "record baru tanpa msg_id sah")
        if _find(s, rec["msg_id"]) is not None:
            return _reject(state, event, "msg_id sudah ada (duplikat)")
        rec = dict(rec)
        rec.setdefault("office_open", s["office_open"])
        s["records"].append(rec)
        mid = rec["msg_id"]
        s["status"][mid] = "NEW"
        d = _redecide(s, mid, "NEW_MESSAGE")
        outcome = f"{mid}: {d['rule']} -> {d['action']}"

    elif et == "OFFICE_STATUS":
        val = event.get("open")
        if not (isinstance(val, int) and not isinstance(val, bool) and val in (0, 1)):
            return _reject(state, event, "status kantor harus 0 atau 1")
        s["office_open"] = val
        for r in s["records"]:
            r["office_open"] = val          # kondisi lingkungan kini; keputusan lama tidak ditulis ulang
        outcome = f"kantor {'BUKA' if val == 1 else 'TUTUP'}; berlaku untuk keputusan berikutnya"

    elif et == "FACT_UPDATE":
        rec = _find(s, mid)
        fields = event.get("fields")
        if rec is None or not isinstance(fields, dict) or not fields:
            return _reject(state, event, "msg_id tidak dikenal atau fields kosong")
        if any(k not in REQUIRED_COLUMNS or k == "msg_id" for k in fields):
            return _reject(state, event, "field tidak dikenal")
        rec.update(fields)
        s["status"][mid] = "NEW"
        d = _redecide(s, mid, "FACT_UPDATE")
        outcome = f"{mid}: {d['rule']} -> {d['action']}"

    else:
        return _reject(state, event, f"tipe event tidak dikenal: {et!r}")

    s["log"].append({"event": event, "result": "DITERIMA", "outcome": outcome,
                     "before": before, "after": _snapshot(s)})
    return s


def monitor_feedback(state, msg_id, helpful):
    """record_feedback(r, f): umpan balik pengguna membantu (True) / tidak membantu (False)."""
    return update_state(state, {"type": "FEEDBACK", "msg_id": msg_id, "helpful": helpful})


def summary(state):
    """Ringkas: {msg_id: (status, aksi_terakhir)}."""
    return _snapshot(state)
