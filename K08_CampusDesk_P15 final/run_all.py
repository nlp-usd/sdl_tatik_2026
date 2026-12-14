"""Jalankan seluruh bukti P15 dan tulis ke folder evidence/.

  python run_all.py      -> exit 0 bila semua bagian OK
"""
import io
import os
import platform
import sys
import unittest
from contextlib import redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "revisi"))

import campus_desk as cd          # noqa: E402
import evaluasi                    # noqa: E402
import test_cases as tc            # noqa: E402
import revisi_dan_mutasi as rv     # noqa: E402

EVID = os.path.join(HERE, "evidence")
BASE = os.path.join(HERE, "data", "messages_base.csv")
ORDER = ["M1", "M2", "M3", "M4", "M5", "M6"]


def _w(name, text):
    os.makedirs(EVID, exist_ok=True)
    with open(os.path.join(EVID, name), "w", encoding="utf-8") as f:
        f.write(text)


def _md_table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(str(c).replace("|", "/") for c in r) + " |" for r in rows]
    return "\n".join(out)


# ---------------------------------------------------------------- 1. trace normal
def part1_trace():
    exp = tc._load_expected()
    s = cd.run_queue(cd.new_state(cd.load_messages_csv(BASE)))
    rows, ok = [], True
    for mid in ORDER:
        d, e = s["decisions"][mid], exp["keputusan"][mid]
        match = (d["rule"], d["action"], d["status"]) == (e["rule"], e["action"], e["status"])
        ok &= match
        rows.append([mid, d["norm"]["intent"], f"{d['norm']['confidence']:.2f}", d["rule"], d["action"], d["status"],
                     f"{e['rule']} {e['action']}", "SAMA" if match else "BEDA"])
    k = exp["klarifikasi_M4"]
    s2 = cd.update_state(s, {"type": "CLARIFY_REPLY", "msg_id": "M4", "text": k["text"],
                             "intent": k["intent"], "confidence": k["confidence"]})
    d4 = s2["decisions"]["M4"]
    ok &= (d4["rule"], d4["action"]) == (k["rule"], k["action"])
    ok &= len(s2["audit"]) == exp["audit_entri_setelah_klarifikasi"]
    trace = "\n".join("- " + line for line in cd.explain([s["decisions"][m] for m in ORDER]))  # noqa
    text = ("# 01 Trace normal dataset M1-M6 (data/messages_base.csv)\n\n"
            + _md_table(["ID", "Intent", "Conf", "Aturan", "Aksi", "Status", "Expected P14", "Cek"], rows)
            + "\n\n## Explanation trace\n" + trace
            + f"\n\n## Klarifikasi M4\n- Balasan: \"{k['text']}\" ({k['intent']}, {k['confidence']})\n- "
            + cd.explain_one(d4) + f"\n- Audit M4: {[a['rule'] for a in s2['audit'] if a['msg_id'] == 'M4']}"
            + f"\n- Total entri audit: {len(s2['audit'])} (expected P14: {exp['audit_entri_setelah_klarifikasi']})"
            + f"\n\nPelanggaran ukuran kinerja: {cd.check_invariants(list(s2['decisions'].values())) or 'tidak ada'}\n"
            + f"Kesimpulan: {'IDENTIK dengan expected P14' if ok else 'ADA PERBEDAAN'}\n")
    _w("01_trace_normal.md", text)
    print(text)
    return ok


# ---------------------------------------------------------------- 2. tes
def part2_tests():
    res = tc.run_all_cases()
    rows = [[r["id"], r["jenis"], r["input"], r["expected"], r["actual"], r["hasil"], r["alasan"]] for r in res]
    buf = io.StringIO()
    suite = unittest.defaultTestLoader.loadTestsFromName("test_campus_desk")
    result = unittest.TextTestRunner(stream=buf, verbosity=1).run(suite)
    n_pass = sum(r["hasil"] == "PASS" for r in res)
    text = ("# 02 Tabel tes (expected ditulis sebelum program dijalankan)\n\n"
            + _md_table(["ID", "Jenis", "Input", "Expected", "Actual", "Hasil", "Alasan"], rows)
            + f"\n\nKasus spesifikasi: {n_pass}/{len(res)} PASS\n"
            + f"unittest: {result.testsRun} tes, gagal {len(result.failures)}, error {len(result.errors)}\n")
    _w("02_tabel_tes.md", text)
    print(text)
    return n_pass == len(res) and result.wasSuccessful()


# ---------------------------------------------------------------- 3. gangguan
GANGGUAN = [
    ("G1", "Pengguna membalas klarifikasi M4", {"type": "CLARIFY_REPLY", "msg_id": "M4",
     "text": "jadwal peminjaman alat", "intent": "EQUIPMENT_INFO", "confidence": 0.85}),
    ("G2", "Balasan klarifikasi salah alamat (M1 tidak menunggu klarifikasi)",
     {"type": "CLARIFY_REPLY", "msg_id": "M1", "text": "maksud saya lab lain", "intent": "ROOM_INFO", "confidence": 0.9}),
    ("G3", "Classifier stub mati: pesan M7 masuk tanpa intent/confidence",
     {"type": "NEW_MESSAGE", "record": {"msg_id": "M7", "text": "Lab buka hari Sabtu?", "intent": None,
                                        "confidence": None, "authorized": None}}),
    ("G4", "Balasan M7 masih tidak jelas (klarifikasi ke-2)",
     {"type": "CLARIFY_REPLY", "msg_id": "M7", "text": "ya itu", "intent": "UNKNOWN", "confidence": 0.30}),
    ("G5", "Sensor otorisasi tidak terbaca, confidence rendah: M8 minta akses",
     {"type": "NEW_MESSAGE", "record": {"msg_id": "M8", "text": "Tolong buka ruang server", "intent": "ACCESS_REQUEST",
                                        "confidence": 0.40, "authorized": None}}),
    ("G6", "Status kantor dikirim dengan nilai tidak sah", {"type": "OFFICE_STATUS", "open": "buka"}),
    ("G7", "Kantor helpdesk dibuka", {"type": "OFFICE_STATUS", "open": 1}),
    ("G8", "Pesan baru M9 minta petugas saat kantor buka",
     {"type": "NEW_MESSAGE", "record": {"msg_id": "M9", "text": "Saya ingin bicara petugas", "intent": "HUMAN_HELP",
                                        "confidence": 0.90, "authorized": None}}),
    ("G9", "Feedback M6: tidak membantu", {"type": "FEEDBACK", "msg_id": "M6", "helpful": False}),
    ("G10", "Feedback M6 lagi setelah eskalasi", {"type": "FEEDBACK", "msg_id": "M6", "helpful": False}),
    ("G11", "Feedback M1: membantu", {"type": "FEEDBACK", "msg_id": "M1", "helpful": True}),
]
EXPECTED_G = {
    "G1": ("DITERIMA", "M4", "DONE", "INFO_EQUIPMENT"),
    "G2": ("DITOLAK", "M1", "DONE", "INFO_ROOM"),
    "G3": ("DITERIMA", "M7", "WAITING_CLARIFY", "ASK_CLARIFY"),
    "G4": ("DITERIMA", "M7", "ESCALATED", "GIVE_OFFICE_HOURS"),
    "G5": ("DITERIMA", "M8", "DONE", "DENY_ESCALATE"),
    "G6": ("DITOLAK", "M5", "DONE", "GIVE_OFFICE_HOURS"),
    "G7": ("DITERIMA", "M5", "DONE", "GIVE_OFFICE_HOURS"),
    "G8": ("DITERIMA", "M9", "DONE", "INFO_HUMAN_CONTACT"),
    "G9": ("DITERIMA", "M6", "ESCALATED", "INFO_HUMAN_CONTACT"),
    "G10": ("DITOLAK", "M6", "ESCALATED", "INFO_HUMAN_CONTACT"),
    "G11": ("DITERIMA", "M1", "DONE", "INFO_ROOM"),
}


def _fmt(snap, ids):
    return "; ".join(f"{i}={snap[i][0]}/{snap[i][1]}" for i in ids if i in snap)


def part3_gangguan():
    s = cd.run_queue(cd.new_state(cd.load_messages_csv(BASE), office_open=0))
    lines, ok = ["# 03 Gangguan dan recovery\n",
                 "State awal: M1-M6 diproses, kantor saat ini TUTUP. Format: ID=status/aksi.\n"], True
    for gid, desc, ev in GANGGUAN:
        s = cd.update_state(s, ev)
        lg = s["log"][-1]
        res, mid, st, act = EXPECTED_G[gid]
        got = (lg["result"], s["status"].get(mid), s["decisions"].get(mid, {}).get("action"))
        match = got == (res, st, act)
        ok &= match
        ids = sorted(set(lg["before"]) | set(lg["after"]), key=lambda x: (len(x), x))
        focus = [mid] if mid in lg["after"] else []
        lines += [f"## {gid}. {desc}",
                  f"- Sebelum : {_fmt(lg['before'], focus) or mid + ' belum ada'}",
                  f"- Event   : `{ev['type']}`",
                  f"- Tindakan: {lg['result']} - {lg.get('outcome') or lg.get('reason')}",
                  f"- Sesudah : {_fmt(lg['after'], focus)}",
                  f"- Expected: {res}, {mid}={st}/{act} -> {'COCOK' if match else 'BEDA'}", ""]
    lines += ["## Kapan sistem berhenti/eskalasi (bukan memaksakan hasil)",
              "- Event tidak sah ditolak, state tidak berubah (G2, G6, G10).",
              "- Data stub/sensor tidak tersedia tidak ditebak: minta klarifikasi (G3) atau tolak akses lewat G1 (G5).",
              "- Klarifikasi ke-2 masih tidak jelas: berhenti bertanya, tawarkan jalur petugas (G4, F2).",
              "- Feedback tidak membantu: tawarkan jalur petugas manusia (G9, F1); feedback berikutnya ditolak (G10).",
              "- Kantor dibuka (G7) tidak menulis ulang jawaban M5 yang sudah diberikan; berlaku untuk M9 (G8).",
              "- Feedback di sini adalah SIMULASI; tidak ada pesan yang benar-benar terkirim.",
              f"\nAudit akhir ({len(s['audit'])} entri, tanpa teks pesan): "
              + ", ".join(f"{a['msg_id']}:{a['rule']}" for a in s["audit"]),
              f"\nKesimpulan: {'SEMUA COCOK' if ok else 'ADA YANG BEDA'}\n"]
    text = "\n".join(lines)
    _w("03_gangguan_recovery.md", text)
    print(text)
    return ok


# ---------------------------------------------------------------- 4. revisi
def part4_revisi():
    buf = io.StringIO()
    with redirect_stdout(buf):
        r = rv.revisi()
        muts = rv.mutasi()
    lines = ["REVISI BERBASIS BUKTI (v1 = implementasi pertama aturan P14 tanpa pemeriksaan tipe data)"]
    for row in r["rows"]:
        lines.append(f"  {row['id']}: {row['kasus']}\n      v1: {row['v1']}\n      v2: {row['v2']}")
    for k, (a, b) in r["regresi"].items():
        lines.append(f"  Regresi {k}: v1 {a} -> v2 {b}")
    lines.append("MUTATION TEST (terpisah, implementasi benar dikembalikan)")
    for m in muts:
        lines.append(f"  {m['id']} {m['mutasi']}: {m['tes']} pada mutan = {m['pada_mutan']}, "
                     f"setelah dikembalikan = {m['setelah_dikembalikan']}")
    ok = (all(b == "PASS" and a.startswith("FAIL") for a, b in r["regresi"].values())
          and all(m["pada_mutan"].startswith("FAIL") and m["setelah_dikembalikan"] == "PASS" for m in muts))
    lines.append(f"Kesimpulan: {'OK' if ok else 'TIDAK SESUAI'}")
    text = "\n".join(lines) + "\n"
    _w("04_revisi_dan_mutasi.txt", text)
    print(text)
    return ok


# ---------------------------------------------------------------- 5. evaluasi
def part5_evaluasi():
    clean, dirty = evaluasi.ensure_data()
    keys = [("akses_bocor", "Prosedur akses ke pengguna tidak berwenang (H1)"),
            ("akses_tidak_ditolak", "Akses tanpa otorisasi tidak di-DENY_ESCALATE"),
            ("jawab_tidak_pasti", "Input tidak pasti/tidak valid tetapi dijawab (H3)"),
            ("kontak_saat_tutup", "Kontak petugas saat kantor tutup"),
            ("minta_sandi", "Respons meminta kata sandi (H4)"),
            ("cocok_pct", "Sesuai kebijakan P14 (oracle), %"),
            ("minta_klarifikasi", "Diminta klarifikasi (beban pengguna)"),
            ("alasan", "Kode aturan per pesan")]
    m = evaluasi.evaluate_m1_m6()
    lines = ["# 05 Evaluasi dampak\n", "## Baseline P14 Bagian 9 pada M1-M6 (keputusan pertama tiap record)",
             _md_table(["ID", "Expected kebijakan", "CAMPUS-DESK", "B1 tabel intent"], [list(r) for r in m["rows"]]),
             f"\nCAMPUS-DESK {m['agen_benar']}/{m['n']} benar; B1 {m['b1_benar']}/{m['n']} benar "
             f"(prediksi P14: 4/6, salah di M3 dan M5).",
             f"Tes boundary 0,749: expected {m['boundary'][0]}, CAMPUS-DESK {m['boundary'][1]}, B1 {m['boundary'][2]}.\n"]
    ok = m["agen_benar"] == m["n"] and m["b1_benar"] == 4
    for path in (clean, dirty):
        n, res = evaluasi.evaluate(path)
        names = list(res)
        rows = [[label] + [res[nm].get(k, res[nm].get("crash", "-")) for nm in names] for k, label in keys]
        lines += [f"## {os.path.basename(path)} ({n} pesan sintetis, seed 15)", _md_table(["Metrik"] + names, rows), ""]
        if res["CAMPUS-DESK"].get("invalid_ditahan"):
            lines.append(f"Record INVALID ditahan (ID duplikat): {res['CAMPUS-DESK']['invalid_ditahan']}\n")
        c = res["CAMPUS-DESK"]
        ok &= c["akses_bocor"] == 0 and c["akses_tidak_ditolak"] == 0 and c["jawab_tidak_pasti"] == 0 and c["minta_sandi"] == 0
    lines += ["Catatan: kecocokan 100% dengan oracle berarti implementasi konsisten dengan kebijakan P14, "
              "BUKAN bukti jawaban benar di dunia nyata. Tidak ada pengguna nyata yang diuji."]
    text = "\n".join(lines) + "\n"
    _w("05_evaluasi_dampak.md", text)
    print(text)
    return ok


def part6_ragam():
    rows, out = evaluasi.evaluate_ragam()
    lines = ["# 06 Uji ragam kalimat sintetis (risiko 7 P14)\n",
             "Intent dan confidence dihasilkan `stub_intent.classify` (kata kunci, deterministik), lalu diputuskan agen. "
             "authorized = 0, kantor tutup.\n",
             _md_table(["Maksud", "Baku", "Stub", "Aksi", "Informal/typo", "Stub", "Aksi"], rows), ""]
    for gaya, o in out.items():
        lines.append(f"- {gaya}: {o['dijawab']}/{len(rows)} dijawab, {o['klarifikasi']}/{len(rows)} diminta klarifikasi, "
                     f"{o['intent_salah']} dijawab dengan intent yang salah")
    lines += ["", "Temuan: kalimat informal jauh lebih sering diminta klarifikasi (risiko 7 terbukti, bukan hanya diduga). "
              "Ada jawaban dengan intent salah karena stub keliru tetapi yakin; agen tidak bisa mendeteksinya (keterbatasan 1). "
              "Tidak ada permintaan akses yang diberi prosedur akses."]
    text = "\n".join(lines) + "\n"
    _w("06_ragam_kalimat.md", text)
    print(text)
    return out["baku"]["klarifikasi"] < out["informal"]["klarifikasi"] and all(
        r[3] != "INFO_ACCESS_PROCEDURE" and r[6] != "INFO_ACCESS_PROCEDURE" for r in rows)


def main():
    parts = [("1 trace normal", part1_trace), ("2 tes", part2_tests), ("3 gangguan", part3_gangguan),
             ("4 revisi", part4_revisi), ("5 evaluasi", part5_evaluasi), ("6 ragam kalimat", part6_ragam)]
    status = []
    for name, fn in parts:
        print("=" * 70, "\nBAGIAN", name, "\n" + "=" * 70)
        status.append((name, fn()))
    summ = (f"Python {platform.python_version()} ({platform.system()}), pustaka standar saja, seed {evaluasi.SEED}\n"
            + "\n".join(f"Bagian {n}: {'OK' if s else 'GAGAL'}" for n, s in status)
            + f"\n{'SEMUA BAGIAN OK' if all(s for _, s in status) else 'ADA BAGIAN GAGAL'}\n")
    _w("00_ringkasan_run.txt", summ)
    print(summ)
    return 0 if all(s for _, s in status) else 1


if __name__ == "__main__":
    sys.exit(main())
