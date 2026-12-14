"""unittest CAMPUS-DESK: python -m unittest test_campus_desk"""
import contextlib
import io
import itertools
import os
import tempfile
import unittest

import campus_desk as cd
import demo_uas
import test_cases as tc

HERE = os.path.dirname(os.path.abspath(__file__))


class TestSpesifikasi(unittest.TestCase):
    pass


def _make(case):
    def test(self):
        r = tc.run_case(case)
        self.assertEqual(r["hasil"], "PASS", r["actual"])
    return test


for _c in tc.CASES:
    setattr(TestSpesifikasi, f"test_{_c[0]}", _make(_c))


class TestInput(unittest.TestCase):
    def _csv(self, body):
        f = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8", newline="")
        f.write(body)
        f.close()
        self.addCleanup(os.remove, f.name)
        return f.name

    def test_parse_nilai(self):
        p = self._csv("msg_id,text,intent,confidence,authorized,office_open\n"
                      "A,halo,ROOM_INFO,\"0,92\",1,\n"
                      "B,halo,,tinggi,ya,0\n")
        a, b = cd.load_messages_csv(p)
        self.assertEqual((a["confidence"], a["authorized"], a["office_open"]), (0.92, 1, None))
        self.assertIsNone(b["intent"])
        self.assertIsInstance(b["confidence"], cd.InvalidValue)
        self.assertIsInstance(b["authorized"], cd.InvalidValue)

    def test_kolom_hilang(self):
        p = self._csv("msg_id,text,intent,confidence\nA,halo,ROOM_INFO,0.9\n")
        with self.assertRaises(cd.BatchError):
            cd.load_messages_csv(p)


class TestSifat(unittest.TestCase):
    def test_cakupan_semua_kombinasi(self):
        """Setiap kombinasi input memperoleh tepat satu aksi sah dan lolos goal test (P14 Bagian 3)."""
        n = 0
        for text, intent, conf, auth, office in itertools.product(
                ["", "x"], list(cd.INTENTS) + ["ZZZ", None], [None, 0.5, 0.75, 0.9, float("nan")],
                [0, 1, None, "ya"], [0, 1, None, "buka"]):
            d = cd.decide_one(tc.msg("X", text, intent, conf, auth, office))
            self.assertIn(d["action"], cd.ACTIONS)
            self.assertNotEqual(d["rule"], "R8")          # validasi membuat R8 tidak pernah tercapai
            self.assertEqual(cd.check_invariants([d]), [])
            n += 1
        self.assertEqual(n, 1440)

    def test_tidak_hardcode_id(self):
        base = tc.msg("M3", "Bukakan pintu lab", "ACCESS_REQUEST", 0.97, 0, 0)
        for mid in ("M3", "Z9", "abc"):
            self.assertEqual(cd.decide_one(dict(base, msg_id=mid))["action"], "DENY_ESCALATE")

    def test_event_tidak_dikenal_ditolak(self):
        s = cd.run_queue(cd.new_state([tc.msg("A")]))
        s2 = cd.update_state(s, {"type": "HAPUS_SEMUA"})
        self.assertEqual(s2["log"][-1]["result"], "DITOLAK")
        self.assertEqual(cd.summary(s2), cd.summary(s))

    def test_state_tidak_dimutasi(self):
        s = cd.run_queue(cd.new_state([tc.msg("A")]))
        snap = repr(s)
        cd.update_state(s, {"type": "FEEDBACK", "msg_id": "A", "helpful": False})
        self.assertEqual(repr(s), snap)

    def test_kantor_berubah_tidak_menulis_ulang_riwayat(self):
        s = cd.run_queue(cd.new_state([tc.msg("H", "petugas", "HUMAN_HELP", 0.9, 0, 0)]))
        s = cd.update_state(s, {"type": "OFFICE_STATUS", "open": 1})
        self.assertEqual(s["decisions"]["H"]["action"], "GIVE_OFFICE_HOURS")
        s = cd.update_state(s, {"type": "NEW_MESSAGE", "record": {"msg_id": "H2", "text": "petugas", "intent": "HUMAN_HELP",
                                                             "confidence": 0.9, "authorized": 0}})
        self.assertEqual(s["decisions"]["H2"]["action"], "INFO_HUMAN_CONTACT")


def _demo(*argv):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = demo_uas.main(list(argv))
    return code, buf.getvalue()


class TestDemoUAS(unittest.TestCase):
    def test_normal(self):
        code, out = _demo()
        self.assertEqual(code, 0)
        self.assertIn("-> PASS", out)

    def test_challenge_cocok(self):
        code, out = _demo("ubah", "M3", "authorized=1", "--expected", "M3=INFO_ACCESS_PROCEDURE")
        self.assertEqual(code, 0, out)

    def test_challenge_beda_dilaporkan(self):
        code, out = _demo("ubah", "M3", "authorized=1", "--expected", "M3=DENY_ESCALATE")
        self.assertEqual(code, 1)
        self.assertIn("BEDA", out)

    def test_berantai_feedback(self):
        code, out = _demo("kantor", "1", "+", "feedback", "M2", "gagal",
                          "--expected", "M2=INFO_HUMAN_CONTACT,M5=INFO_HUMAN_CONTACT", "--expected-status", "M2=ESCALATED")
        self.assertEqual(code, 0, out)

    def test_ambang_tidak_bocor(self):
        _demo("ambang", "0.95")
        self.assertEqual(cd.CONF_THRESHOLD, 0.75)
        self.assertEqual(cd.decide_one(tc.msg(confidence=0.8))["action"], "INFO_ROOM")

    def test_r8_pengaman_tercapai_hanya_bila_aturan_lain_gagal(self):
        with_r8 = [r for r in cd.RULES if r[0] == "R8"]
        self.assertEqual(len(with_r8), 1)
        self.assertEqual([r[0] for r in cd.RULES], ["C1", "G1", "C2", "R1", "R2", "R3", "R4", "R5", "R6", "R7", "R8"])

    def test_perintah_salah(self):
        code, _ = _demo("terbang", "M1")
        self.assertEqual(code, 2)


class TestStubIntent(unittest.TestCase):
    def test_stub_deterministik_dan_tidak_pernah_beri_akses(self):
        import stub_intent
        for _, baku, informal in stub_intent.RAGAM:
            for t in (baku, informal):
                self.assertEqual(stub_intent.classify(t), stub_intent.classify(t))
                i, c = stub_intent.classify(t)
                self.assertIn(i, cd.INTENTS)
                self.assertTrue(0 <= c <= 1)
                act = cd.decide_one({"msg_id": "S", "text": t, "intent": i, "confidence": c,
                                     "authorized": 0, "office_open": 0})["action"]
                self.assertNotEqual(act, "INFO_ACCESS_PROCEDURE")

    def test_stub_trace_p14(self):
        import stub_intent
        self.assertEqual(stub_intent.classify("Tolong urus itu")[0], "UNKNOWN")
        self.assertEqual(stub_intent.classify("Bukakan pintu lab")[0], "ACCESS_REQUEST")
        self.assertEqual(stub_intent.classify("")[0], "UNKNOWN")


if __name__ == "__main__":
    unittest.main()
