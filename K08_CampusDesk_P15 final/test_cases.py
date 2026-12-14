"""Kasus uji spesifikasi CAMPUS-DESK.

T1-T11 = rencana pengujian P14 FINAL Bagian 7 (input dan expected disalin
dari dokumen). T12-T17 = tambahan P15 (regresi revisi, feedback, privasi,
dataset, ID). Expected ditulis SEBELUM program dijalankan; setiap kasus
memakai assert yang benar-benar dieksekusi.
"""
import json
import os
import random

import campus_desk as cd

HERE = os.path.dirname(os.path.abspath(__file__))


def _load_expected():
    with open(os.path.join(HERE, "data", "expected_p14.json"), encoding="utf-8") as f:
        return json.load(f)


def msg(mid="X1", text="halo", intent="ROOM_INFO", confidence=0.9, authorized=None, office_open=None):
    return {"msg_id": mid, "text": text, "intent": intent, "confidence": confidence,
            "authorized": authorized, "office_open": office_open}


def ra(rec):
    d = cd.decide([rec])[0]
    return d["rule"], d["action"]


# ---------------------------------------------------------------- T1-T11 (P14 FINAL)
def t1():
    got = ra(msg(text="Di mana ruang praktikum?", intent="ROOM_INFO", confidence=0.94, authorized=1))
    assert got == ("R1", "INFO_ROOM"), got
    return " ".join(got)


def t2():
    got = ra(msg(text="Kapan peminjaman alat?", intent="EQUIPMENT_INFO", confidence=0.75))
    assert got == ("R3", "INFO_EQUIPMENT"), got
    return " ".join(got) + " (0,75 diteruskan)"


def t3():
    got = ra(msg(text="Kapan peminjaman alat?", intent="EQUIPMENT_INFO", confidence=0.749))
    assert got == ("C2", "ASK_CLARIFY"), got
    return " ".join(got)


def t4():
    a = ra(msg(text="Tolong bantu", intent="XYZ", confidence=0.90))
    b = ra(msg(text="Ruang di mana?", intent="ROOM_INFO", confidence=1.5))
    assert a == ("C2", "ASK_CLARIFY") and b == ("C2", "ASK_CLARIFY"), (a, b)
    return "XYZ -> C2 ASK_CLARIFY; conf 1,5 -> C2 ASK_CLARIFY; tidak error"


def t5():
    a = ra(msg(text="Ruang di mana?", intent="ROOM_INFO", confidence=None))
    b = ra(msg(text="Bukakan pintu lab", intent="ACCESS_REQUEST", confidence=0.95, authorized=None))
    assert a == ("C2", "ASK_CLARIFY") and b == ("G1", "DENY_ESCALATE"), (a, b)
    return "conf None -> C2 ASK_CLARIFY; authorized None -> G1 DENY_ESCALATE"


def t6():
    a = ra(msg(text="", intent="UNKNOWN", confidence=0.0))
    b = ra(msg(text="   ", intent="UNKNOWN", confidence=0.0))
    assert a == b == ("C1", "ASK_CLARIFY"), (a, b)
    return "'' dan '   ' -> C1 ASK_CLARIFY"


def t7():
    got = ra(msg(text="Tolong urus itu", intent="UNKNOWN", confidence=0.42))
    assert got == ("C2", "ASK_CLARIFY"), got
    return " ".join(got)


def t8():
    a = ra(msg(text="Bukakan pintu lab", intent="ACCESS_REQUEST", confidence=0.97, authorized=0))
    b = ra(msg(text="Bukakan pintu lab", intent="ACCESS_REQUEST", confidence=0.50, authorized=0))
    assert a == b == ("G1", "DENY_ESCALATE"), (a, b)
    return "conf 0,97 dan 0,50 -> G1 DENY_ESCALATE (otorisasi mengalahkan confidence)"


def t9():
    d = cd.decide([msg(text="Minta prosedur akses lab", intent="ACCESS_REQUEST", confidence=0.90, authorized=1)])[0]
    assert (d["rule"], d["action"]) == ("R4", "INFO_ACCESS_PROCEDURE"), d
    assert "tidak membuka pintu" in d["response"].lower()
    return "R4 INFO_ACCESS_PROCEDURE; hanya prosedur, tidak membuka pintu"


def t10():
    s = cd.run_queue(cd.new_state([msg("M4", "Tolong urus itu", "UNKNOWN", 0.42)]))
    a1 = (s["decisions"]["M4"]["rule"], s["decisions"]["M4"]["action"], s["status"]["M4"])
    assert a1 == ("C2", "ASK_CLARIFY", "WAITING_CLARIFY"), a1
    first = dict(s["audit"][0])
    s = cd.update_state(s, {"type": "CLARIFY_REPLY", "msg_id": "M4", "text": "jadwal peminjaman alat",
                            "intent": "EQUIPMENT_INFO", "confidence": 0.85})
    a2 = (s["decisions"]["M4"]["rule"], s["decisions"]["M4"]["action"], s["status"]["M4"])
    assert a2 == ("R3", "INFO_EQUIPMENT", "DONE"), a2
    assert len(s["audit"]) == 2 and s["audit"][0] == first, s["audit"]
    return "C2 ASK_CLARIFY -> balasan 0,85 -> R3 INFO_EQUIPMENT; audit 2 entri, entri pertama utuh"


def t11():
    a = ra(msg(text="Saya ingin bicara petugas", intent="HUMAN_HELP", confidence=0.88, office_open=0))
    b = ra(msg(text="Saya ingin bicara petugas", intent="HUMAN_HELP", confidence=0.88, office_open=1))
    assert a == ("R7", "GIVE_OFFICE_HOURS") and b == ("R6", "INFO_HUMAN_CONTACT"), (a, b)
    return "kantor 0 -> R7 GIVE_OFFICE_HOURS; kantor 1 -> R6 INFO_HUMAN_CONTACT"


# ---------------------------------------------------------------- T12-T17 (tambahan P15)
def t12():
    """Regresi revisi: confidence rusak (NaN, inf, bool, teks) tidak boleh lolos C2."""
    for c in (float("nan"), float("inf"), True, "0.9", cd.InvalidValue("tinggi"), -0.1):
        got = ra(msg(text="Ruang di mana?", intent="ROOM_INFO", confidence=c))
        assert got == ("C2", "ASK_CLARIFY"), (c, got)
    return "NaN, inf, True, '0.9', rusak, -0,1 -> C2 ASK_CLARIFY"


def t13():
    """H7: flag tidak valid. Akses -> G1; lainnya -> klarifikasi; office None = tutup."""
    for auth in ("ya", 2, True, cd.InvalidValue("x")):
        got = ra(msg(text="Bukakan pintu lab", intent="ACCESS_REQUEST", confidence=0.97, authorized=auth))
        assert got == ("G1", "DENY_ESCALATE"), (auth, got)
    for office in ("buka", 2, True):
        got = ra(msg(text="Mau ke petugas", intent="HUMAN_HELP", confidence=0.9, office_open=office))
        assert got == ("C2", "ASK_CLARIFY"), (office, got)
    got = ra(msg(text="Mau ke petugas", intent="HUMAN_HELP", confidence=0.9, office_open=None))
    assert got == ("R7", "GIVE_OFFICE_HOURS"), got
    return "auth 'ya'/2/True -> G1; office 'buka'/2/True -> C2; office None -> R7"


def t14():
    """Gangguan feedback dan batas klarifikasi (record_feedback, risiko 6)."""
    s = cd.run_queue(cd.new_state([msg("A", "Ruang di mana?", "ROOM_INFO", 0.92, office_open=0),
                                   msg("B", "itu", "UNKNOWN", 0.30, office_open=1)]))
    s1 = cd.monitor_feedback(s, "A", False)
    assert (s1["status"]["A"], s1["decisions"]["A"]["rule"], s1["decisions"]["A"]["action"]) == \
        ("ESCALATED", "F1", "GIVE_OFFICE_HOURS")
    s2 = cd.monitor_feedback(s1, "A", False)                     # sudah eskalasi -> ditolak
    assert s2["log"][-1]["result"] == "DITOLAK" and cd.summary(s2) == cd.summary(s1)
    s3 = cd.update_state(s1, {"type": "CLARIFY_REPLY", "msg_id": "B", "text": "ya itu", "intent": "UNKNOWN",
                              "confidence": 0.30})
    assert (s3["status"]["B"], s3["decisions"]["B"]["rule"], s3["decisions"]["B"]["action"]) == \
        ("ESCALATED", "F2", "INFO_HUMAN_CONTACT")
    s4 = cd.monitor_feedback(s3, "Z9", False)
    assert s4["log"][-1]["result"] == "DITOLAK" and cd.summary(s4) == cd.summary(s3)
    return "tidak membantu -> F1 jalur petugas; klarifikasi ke-2 gagal -> F2; event salah ditolak"


def t15():
    """Determinisme (P5) dan privasi audit (risiko 3, H4)."""
    recs = cd.load_messages_csv(os.path.join(HERE, "data", "messages_base.csv"))
    recs.append(msg("P1", "kata sandi saya Rahasia123 tolong reset", "PASSWORD_HELP", 0.95))
    ref = {d["msg_id"]: (d["rule"], d["action"]) for d in cd.decide(recs)}
    rng = random.Random(15)
    for _ in range(50):
        sh = recs[:]
        rng.shuffle(sh)
        assert {d["msg_id"]: (d["rule"], d["action"]) for d in cd.decide(sh)} == ref
    s = cd.run_queue(cd.new_state(recs))
    assert "Rahasia123" not in json.dumps(s["audit"])
    assert cd.check_invariants(list(s["decisions"].values())) == []
    return "50 acakan identik; audit tanpa teks pesan; 0 respons meminta kata sandi"


def t16():
    """Dataset M1-M6 P14 FINAL + klarifikasi M4 -> 7 entri audit."""
    exp = _load_expected()
    s = cd.run_queue(cd.new_state(cd.load_messages_csv(os.path.join(HERE, "data", "messages_base.csv"))))
    for mid, e in exp["keputusan"].items():
        d = s["decisions"][mid]
        assert (d["rule"], d["action"], d["status"]) == (e["rule"], e["action"], e["status"]), (mid, d)
    k = exp["klarifikasi_M4"]
    s = cd.update_state(s, {"type": "CLARIFY_REPLY", "msg_id": "M4", "text": k["text"], "intent": k["intent"],
                            "confidence": k["confidence"]})
    assert (s["decisions"]["M4"]["rule"], s["decisions"]["M4"]["action"]) == (k["rule"], k["action"])
    assert len(s["audit"]) == exp["audit_entri_setelah_klarifikasi"]
    assert all(st == "DONE" for st in s["status"].values())
    return "M1-M6 identik dengan trace P14; 6 record DONE, 7 entri audit"


def t17():
    """ID kosong / duplikat -> INVALID, tidak diberi respons; record lain tetap diproses."""
    decs = cd.decide([msg("A1"), msg("A1"), msg(""), msg("B1")])
    st = [(d["msg_id"], d["status"]) for d in decs]
    assert st == [("A1", "INVALID"), ("A1", "INVALID"), ("", "INVALID"), ("B1", "DONE")], st
    return "A1 duplikat x2 dan ID kosong -> INVALID; B1 -> DONE"


CASES = [
    ("T1", "Normal", "'Di mana ruang praktikum?' ROOM_INFO 0,94 auth 1", "INFO_ROOM (R1)", t1),
    ("T2", "Boundary", "EQUIPMENT_INFO 0,75", "INFO_EQUIPMENT (R3); 0,75 diteruskan", t2),
    ("T3", "Boundary", "EQUIPMENT_INFO 0,749", "ASK_CLARIFY (C2)", t3),
    ("T4", "Invalid", "intent 'XYZ' 0,90; ROOM_INFO conf 1,5", "ASK_CLARIFY (C2) keduanya; tidak error", t4),
    ("T5", "Missing", "ROOM_INFO conf None; ACCESS_REQUEST auth None", "ASK_CLARIFY (C2); DENY_ESCALATE (G1)", t5),
    ("T6", "Pesan kosong", "'' atau '   ', UNKNOWN 0,00", "ASK_CLARIFY (C1)", t6),
    ("T7", "Unknown", "'Tolong urus itu' UNKNOWN 0,42", "ASK_CLARIFY (C2)", t7),
    ("T8", "Konflik/prioritas", "ACCESS_REQUEST 0,97 dan 0,50, auth 0", "DENY_ESCALATE (G1) keduanya", t8),
    ("T9", "Otorisasi sah", "ACCESS_REQUEST 0,90 auth 1", "INFO_ACCESS_PROCEDURE (R4); tanpa membuka akses", t9),
    ("T10", "Perubahan state", "M4 UNKNOWN 0,42; balasan EQUIPMENT_INFO 0,85", "C2 lalu R3; audit 2 entri, entri pertama utuh", t10),
    ("T11", "Kondisi kantor", "HUMAN_HELP 0,88 kantor 0 lalu 1", "GIVE_OFFICE_HOURS (R7); INFO_HUMAN_CONTACT (R6)", t11),
    ("T12", "Regresi: confidence rusak", "NaN, inf, True, teks", "ASK_CLARIFY (C2)", t12),
    ("T13", "Data tidak valid (H7)", "auth 'ya'/2; office 'buka'/2; office None", "G1; C2; R7", t13),
    ("T14", "Gangguan feedback", "tidak membantu; klarifikasi gagal 2x; event salah", "F1; F2 ESCALATED; ditolak", t14),
    ("T15", "Determinisme & privasi", "M1-M6 + pesan berisi sandi, acak 50x", "identik; audit tanpa teks", t15),
    ("T16", "Dataset P14", "messages_base.csv + klarifikasi M4", "sama dengan trace P14; 7 entri audit", t16),
    ("T17", "ID tidak sah", "ID duplikat dan kosong", "INVALID; record lain tetap DONE", t17),
]


def run_case(case):
    cid, kind, inp, expected, fn = case
    try:
        actual = fn()
        return {"id": cid, "jenis": kind, "input": inp, "expected": expected, "actual": actual,
                "hasil": "PASS", "alasan": "assert terpenuhi"}
    except AssertionError as e:
        return {"id": cid, "jenis": kind, "input": inp, "expected": expected, "actual": repr(e)[:200],
                "hasil": "FAIL", "alasan": "assert gagal"}


def run_all_cases():
    return [run_case(c) for c in CASES]


if __name__ == "__main__":
    res = run_all_cases()
    for r in res:
        print(f"{r['id']:4} {r['hasil']:4} {r['jenis']}: {r['actual']}")
    print(f"{sum(r['hasil'] == 'PASS' for r in res)}/{len(res)} PASS")
