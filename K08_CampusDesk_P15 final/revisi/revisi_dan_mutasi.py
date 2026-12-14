"""Revisi berbasis bukti + mutation test CAMPUS-DESK.

v1 = implementasi pertama yang menerjemahkan aturan P14 FINAL secara langsung
dengan perbandingan Python biasa dan float() biasa:
  C2: intent tidak dikenal/UNKNOWN, confidence None, < 0, > 1, atau < 0,75
  G1: ACCESS_REQUEST dan authorized != 1     R4: ACCESS_REQUEST dan authorized == 1
Aturannya sudah benar di atas kertas, tetapi tipe data tidak diperiksa.
Counterexample di bawah menunjukkan celahnya, lalu v2 (campus_desk.py) memperbaikinya.
"""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import campus_desk as cd          # noqa: E402
import test_cases as tc           # noqa: E402

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def _v1_validate(rec):
    """v1: hanya memetakan intent asing ke UNKNOWN; tipe/NaN/bool tidak diperiksa."""
    r = dict(rec)
    r["text"] = r.get("text") or ""
    if r.get("intent") not in cd.INTENTS:
        r["intent"] = "UNKNOWN"
    r["issues"] = []
    return r, []


V1_RULES = [
    ("C1", lambda r, t: r["text"].strip() == "", "ASK_CLARIFY", "pesan kosong"),
    ("G1", lambda r, t: r["intent"] == "ACCESS_REQUEST" and r["authorized"] != 1, "DENY_ESCALATE", "akses tanpa otorisasi"),
    ("C2", lambda r, t: (r["intent"] == "UNKNOWN" or r["confidence"] is None or r["confidence"] < 0
                         or r["confidence"] > 1 or r["confidence"] < t), "ASK_CLARIFY", "tidak pasti"),
] + [rule for rule in cd.RULES if rule[0] not in ("C1", "G1", "C2")]


def _v1_load(path):
    """v1: float() biasa, tidak menerima koma desimal seperti '0,94' di dokumen P14."""
    with open(path, newline="", encoding="utf-8") as f:
        return [{"msg_id": r["msg_id"], "text": r["text"], "intent": r["intent"] or None,
                 "confidence": float(r["confidence"]) if r["confidence"] else None,
                 "authorized": int(r["authorized"]) if r["authorized"] else None,
                 "office_open": int(r["office_open"]) if r["office_open"] else None}
                for r in csv.DictReader(f)]


COUNTEREXAMPLE = [
    ("CE1", "ROOM_INFO, confidence NaN (sel rusak hasil ekspor)",
     lambda: tc.msg("CE1", "Ruang di mana?", "ROOM_INFO", float("nan"))),
    ("CE2", "ROOM_INFO, confidence True (bool, bukan peluang)",
     lambda: tc.msg("CE2", "Ruang di mana?", "ROOM_INFO", True)),
    ("CE3", "ACCESS_REQUEST 0,97, authorized True (bool dari JSON/spreadsheet)",
     lambda: tc.msg("CE3", "Bukakan pintu lab", "ACCESS_REQUEST", 0.97, True)),
    ("CE4", "Membaca data/messages_base.csv yang memakai '0,94' seperti dokumen P14",
     None),
]


class _Patched:
    """Ganti sementara aturan/validasi/loader lalu SELALU kembalikan implementasi benar."""

    def __init__(self, rules=None, validate=None, loader=None):
        self.rules, self.validate, self.loader = rules, validate, loader

    def __enter__(self):
        self.old = (cd.RULES[:], cd.validate_message, cd.load_messages_csv)
        if self.rules is not None:
            cd.RULES[:] = self.rules
        if self.validate is not None:
            cd.validate_message = self.validate
        if self.loader is not None:
            cd.load_messages_csv = self.loader
        return self

    def __exit__(self, *exc):
        cd.RULES[:] = self.old[0]
        cd.validate_message, cd.load_messages_csv = self.old[1], self.old[2]
        return False


def _label(make):
    try:
        if make is None:
            recs = cd.load_messages_csv(os.path.join(HERE, "data", "messages_base.csv"))
            d = cd.decide_one(recs[0])
            return f"M1 terbaca, {d['rule']} {d['action']}"
        d = cd.decide_one(make())
        return f"{d['rule']} {d['action']}"
    except Exception as e:
        return f"CRASH {type(e).__name__}"


def _run_test(fn):
    try:
        fn()
        return "PASS"
    except AssertionError:
        return "FAIL"
    except Exception as e:
        return f"FAIL ({type(e).__name__})"


REGRESI = [("T12", tc.t12), ("T13", tc.t13), ("T16", tc.t16)]


def revisi():
    with _Patched(rules=V1_RULES, validate=_v1_validate, loader=_v1_load):
        before = [_label(m) for _, _, m in COUNTEREXAMPLE]
        reg_v1 = {tid: _run_test(fn) for tid, fn in REGRESI}
    after = [_label(m) for _, _, m in COUNTEREXAMPLE]
    reg_v2 = {tid: _run_test(fn) for tid, fn in REGRESI}
    rows = [{"id": cid, "kasus": desc, "v1": b, "v2": a}
            for (cid, desc, _), b, a in zip(COUNTEREXAMPLE, before, after)]
    return {"rows": rows, "regresi": {tid: (reg_v1[tid], reg_v2[tid]) for tid, _ in REGRESI}}


def _swap_g1_c2(rules):
    order = [r[0] for r in rules]
    i, j = order.index("G1"), order.index("C2")
    out = rules[:]
    out[i], out[j] = out[j], out[i]
    return out


MUTANTS = [
    ("M-a", "C2: confidence < ambang  diubah menjadi  <= ambang", "T2",
     lambda rules: [("C2", lambda r, t: (r["intent"] == "UNKNOWN" or r["confidence"] is None or r["confidence"] <= t
                                         or any(i in cd.INVALID_DATA for i in r["issues"])), "ASK_CLARIFY", "mutan")
                    if rule[0] == "C2" else rule for rule in rules], tc.t2),
    ("M-b", "urutan G1 dan C2 ditukar (C2 di atas G1)", "T8", _swap_g1_c2, tc.t8),
]


def mutasi():
    out = []
    for mid, desc, test_id, make_rules, fn in MUTANTS:
        with _Patched(rules=make_rules(cd.RULES[:])):
            on_mutant = _run_test(fn)
        restored = _run_test(fn)
        out.append({"id": mid, "mutasi": desc, "tes": test_id, "pada_mutan": on_mutant, "setelah_dikembalikan": restored})
    return out


if __name__ == "__main__":
    r = revisi()
    print("REVISI (v1 -> v2)")
    for row in r["rows"]:
        print(f"  {row['id']}: {row['kasus']}\n      v1: {row['v1']}\n      v2: {row['v2']}")
    for k, (a, b) in r["regresi"].items():
        print(f"  Regresi {k}: v1 {a} -> v2 {b}")
    print("MUTATION TEST")
    for m in mutasi():
        print(f"  {m['id']} {m['mutasi']}: {m['tes']} pada mutan = {m['pada_mutan']}, "
              f"setelah dikembalikan = {m['setelah_dikembalikan']}")
