"""Skrip demo UAS CAMPUS-DESK.

  python demo_uas.py                         demo normal M1-M6 + trace + tes T1
  python demo_uas.py tes                     semua kasus uji (T1-T11 P14 + T12-T17) + unittest
  python demo_uas.py <langkah> [+ <langkah> ...] [--expected ID=AKSI,...] [--expected-status ID=STATUS,...]

Langkah kondisi (mengubah input, lalu agen dijalankan ulang dari awal):
  ubah ID field=nilai      contoh: ubah M3 authorized=1 | ubah M1 confidence=0.74
  hilang ID field          data tidak tersedia (None), contoh: hilang M3 authorized
  kantor 0|1               tutup/buka kantor helpdesk untuk semua pesan
  ambang X                 ubah ambang confidence C2, contoh: ambang 0.9
Langkah event (terjadi setelah antrean diproses):
  balas ID "teks" INTENT CONF        balasan klarifikasi
  feedback ID gagal|ok               umpan balik pengguna (tidak membantu / membantu)
  pesan ID "teks" INTENT CONF [AUTH] pesan baru masuk

Exit code: 0 = jalan & cocok (atau tanpa expected), 1 = actual BEDA dari expected, 2 = perintah salah.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import campus_desk as cd      # noqa: E402

BASE = os.path.join(HERE, "data", "messages_base.csv")


class Usage(Exception):
    pass


def _val(field, raw):
    if raw.lower() in ("", "kosong", "none"):
        return None
    if field == "confidence":
        try:
            return float(raw.replace(",", "."))
        except ValueError:
            return raw                       # tetap rusak -> divalidasi sebagai tidak sah
    if field in ("authorized", "office_open"):
        return int(raw) if raw in ("0", "1") else raw
    return raw


def _parse_steps(tokens):
    steps, cur = [], []
    for t in tokens + ["+"]:
        if t == "+":
            if cur:
                steps.append(cur)
            cur = []
        else:
            cur.append(t)
    return steps


def _find(records, mid):
    for r in records:
        if r["msg_id"] == mid:
            return r
    raise Usage(f"ID {mid} tidak ada di data")


def apply(records, steps):
    """Kembalikan (state akhir, daftar deskripsi tindakan)."""
    recs = [dict(r) for r in records]
    threshold, office, events, desc = cd.CONF_THRESHOLD, None, [], []
    for st in steps:
        cmd, args = st[0].lower(), st[1:]
        if cmd == "ubah":
            if len(args) != 2 or "=" not in args[1]:
                raise Usage("format: ubah ID field=nilai")
            field, raw = args[1].split("=", 1)
            if field not in cd.REQUIRED_COLUMNS or field == "msg_id":
                raise Usage(f"field tidak dikenal: {field}")
            _find(recs, args[0])[field] = _val(field, raw)
            desc.append(f"ubah {args[0]}.{field} = {raw!r}")
        elif cmd == "hilang":
            if len(args) != 2 or args[1] not in cd.REQUIRED_COLUMNS or args[1] == "msg_id":
                raise Usage("format: hilang ID field")
            _find(recs, args[0])[args[1]] = None
            desc.append(f"{args[0]}.{args[1]} tidak tersedia (None)")
        elif cmd == "kantor":
            if args not in (["0"], ["1"]):
                raise Usage("format: kantor 0|1")
            office = int(args[0])
            for r in recs:
                r["office_open"] = office
            desc.append(f"kantor helpdesk {'BUKA' if office else 'TUTUP'}")
        elif cmd == "ambang":
            try:
                threshold = float(args[0].replace(",", "."))
            except (IndexError, ValueError):
                raise Usage("format: ambang 0.9")
            if not 0 <= threshold <= 1:
                raise Usage("ambang harus 0..1")
            desc.append(f"ambang C2 = {threshold}")
        elif cmd == "balas":
            if len(args) < 4:
                raise Usage('format: balas ID "teks" INTENT CONF')
            events.append({"type": "CLARIFY_REPLY", "msg_id": args[0], "text": " ".join(args[1:-2]),
                           "intent": args[-2], "confidence": _val("confidence", args[-1])})
        elif cmd == "feedback":
            if len(args) != 2 or args[1] not in ("gagal", "ok"):
                raise Usage("format: feedback ID gagal|ok")
            events.append({"type": "FEEDBACK", "msg_id": args[0], "helpful": args[1] == "ok"})
        elif cmd == "pesan":
            if len(args) < 4:
                raise Usage('format: pesan ID "teks" INTENT CONF [AUTH]')
            auth = None
            if args[-1] in ("0", "1") and len(args) >= 5:
                auth, args = int(args[-1]), args[:-1]
            events.append({"type": "NEW_MESSAGE", "record": {"msg_id": args[0], "text": " ".join(args[1:-2]),
                           "intent": args[-2], "confidence": _val("confidence", args[-1]), "authorized": auth}})
        else:
            raise Usage(f"langkah tidak dikenal: {cmd}")
    if office is None:
        office = 0          # status kantor terkini tidak diketahui -> dianggap tutup (H7 P14)
    s = cd.run_queue(cd.new_state(recs, office_open=office, threshold=threshold))
    for ev in events:
        s = cd.update_state(s, ev)
        lg = s["log"][-1]
        desc.append(f"event {ev['type']} {ev.get('msg_id') or ev.get('record', {}).get('msg_id')}: "
                    f"{lg['result']} - {lg.get('outcome') or lg.get('reason')}")
    return s, desc


def _table(s, ids, mark=None):
    print(f"  {'ID':4} {'STATUS':16} {'ATURAN':6} AKSI")
    for i in ids:
        d = s["decisions"].get(i, {})
        flag = "  <- berubah" if mark and i in mark else ""
        print(f"  {i:4} {s['status'].get(i, '-'):16} {str(d.get('rule')):6} {d.get('action')}{flag}")


def _parse_expect(spec, name):
    out = {}
    if not spec:
        return out
    for part in spec.split(","):
        if "=" not in part:
            raise Usage(f"format {name}: ID=NILAI,ID=NILAI")
        k, v = part.split("=", 1)
        out[k.strip()] = v.strip().upper()
    return out


def demo_normal(path):
    import test_cases as tc
    s = cd.run_queue(cd.new_state(cd.load_messages_csv(path)))
    ids = [r["msg_id"] for r in s["records"]]
    print("CAMPUS-DESK - demo normal (data:", os.path.relpath(path, HERE) + ")\n")
    _table(s, ids)
    print("\nExplanation trace:")
    for line in cd.explain([s["decisions"][i] for i in ids]):
        print("  " + line)
    print("\nPelanggaran ukuran kinerja:", cd.check_invariants(list(s["decisions"].values())) or "tidak ada")
    r = tc.run_case(tc.CASES[0])
    print(f"\nTes {r['id']} ({r['jenis']}): expected {r['expected']} | actual {r['actual']} -> {r['hasil']}")
    return 0 if r["hasil"] == "PASS" else 1


def run_tests():
    import unittest
    import test_cases as tc
    res = tc.run_all_cases()
    for r in res:
        print(f"{r['id']:4} {r['hasil']:4} {r['jenis']}: {r['actual']}")
    n = sum(r["hasil"] == "PASS" for r in res)
    print(f"Kasus spesifikasi: {n}/{len(res)} PASS\n")
    result = unittest.TextTestRunner(verbosity=1).run(unittest.defaultTestLoader.loadTestsFromName("test_campus_desk"))
    return 0 if n == len(res) and result.wasSuccessful() else 1


def main(argv):
    path, exp_a, exp_s, tokens = BASE, None, None, []
    it = iter(argv)
    for a in it:
        if a == "--data":
            path = next(it, "")
        elif a == "--expected":
            exp_a = next(it, "")
        elif a == "--expected-status":
            exp_s = next(it, "")
        else:
            tokens.append(a)
    try:
        if not tokens:
            return demo_normal(path)
        if tokens == ["tes"]:
            return run_tests()
        exp_action = _parse_expect(exp_a, "--expected")
        exp_status = _parse_expect(exp_s, "--expected-status")
        records = cd.load_messages_csv(path)
        before = cd.run_queue(cd.new_state(records))
        after, desc = apply(records, _parse_steps(tokens))
    except Usage as e:
        print("PERINTAH SALAH:", e)
        print(__doc__)
        return 2
    ids = [r["msg_id"] for r in after["records"]]
    changed = {i for i in ids if (before["status"].get(i), before["decisions"].get(i, {}).get("action"))
               != (after["status"].get(i), after["decisions"].get(i, {}).get("action"))}
    print("SEBELUM:")
    _table(before, [r["msg_id"] for r in before["records"]])
    print("\nTINDAKAN:")
    for d in desc:
        print("  - " + d)
    print("\nSESUDAH:")
    _table(after, ids, changed)
    if changed:
        print("\nTrace yang berubah:")
        for i in sorted(changed, key=ids.index):
            if i in after["decisions"]:
                print("  " + cd.explain_one(after["decisions"][i]))
    print("\nPelanggaran ukuran kinerja:", cd.check_invariants(list(after["decisions"].values())) or "tidak ada")
    if not exp_action and not exp_status:
        return 0
    bad = []
    for i, v in exp_action.items():
        got = after["decisions"].get(i, {}).get("action")
        print(f"  expected {i} aksi {v:22} actual {got} -> {'COCOK' if got == v else 'BEDA'}")
        bad += [i] if got != v else []
    for i, v in exp_status.items():
        got = after["status"].get(i)
        print(f"  expected {i} status {v:20} actual {got} -> {'COCOK' if got == v else 'BEDA'}")
        bad += [i] if got != v else []
    print("HASIL:", "COCOK" if not bad else f"BEDA pada {sorted(set(bad))} - jelaskan dari trace, jangan ganti expected")
    return 0 if not bad else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
