"""Definisi kasus uji. Expected ditetapkan SEBELUM program dijalankan (T1-T14 dari rencana
P14 bagian 7; T15+ ditambahkan di P15). Dipakai oleh test_engine.py (assert) dan
run_tests.py (tabel evidence)."""
# ==================== RINGKASAN FILE ====================
# cases.py = DEFINISI SEMUA KASUS UJI (T1 s.d. T39). Dipakai bersama oleh:
#   - test_engine.py (unit test dengan assert sungguhan)
#   - run_tests.py   (tabel bukti: ID | input | expected | actual | PASS/FAIL | alasan)
# Dua jenis kasus:
#   - STATIC  : data tetap -> cukup satu panggilan diagnose(), bandingkan aksi dengan expected
#   - DYNAMIC : fungsi tN() untuk skenario yang butuh beberapa langkah (feedback, dataset, dsb.)
# Prinsip: nilai EXPECTED ditetapkan SEBELUM program dijalankan (bukan disesuaikan dengan hasil).
# Enam kategori tes: normal, boundary (batas), invalid, missing/unknown, konflik/prioritas,
# gangguan, plus etika/privasi dan limitasi.
from __future__ import annotations

# os: menyusun path file.
import os
# re: ekspresi reguler (regex) untuk mencari pola teks (dipakai tes T29 dan T30).
import re
# sys: mengatur jalur impor.
import sys
# tempfile: membuat file sementara (dipakai tes T39).
import tempfile
# dataclass: pembuat class penyimpan data.
from dataclasses import dataclass
# Type hint saja.
from typing import Callable, Dict, List, Optional, Tuple

# Tambahkan folder induk (root proyek) ke jalur impor agar `import device_help` berhasil.
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

# Impor semua yang dibutuhkan tes: teks saran, konstanta state, baseline, diagnosis, loader, feedback, buka kasus.
from device_help import (ADVICE, S_ESCALATE_TECH, S_FOLLOW_UP, S_READY, S_RECOMMENDED,  # noqa: E402
                         S_STOPPED, baseline_decision, diagnose, load_records, monitor_feedback,
                         open_case)

# Lokasi folder data/ (di luar folder tests).
DATA = os.path.join(os.path.dirname(__file__), "..", "data")
# Jawaban yang diharapkan untuk dataset awal D1-D6 menurut worked example laporan P14.
EXPECTED_P14 = {"D1": "READY", "D2": "CHECK_POWER", "D3": "CHECK_CABLE",
                "D4": "DIAG_NETWORK", "D5": "GUIDE_OFFICIAL_LOGIN", "D6": "STOP_ESCALATE"}


# Pembuat data uji singkat. Urutan argumen: sensor_ok, temp_c, power_led, link_led, ping_ok, auth_ok (id opsional).
# Contoh rec(1, 40, 1, 1, 1, 1) = sensor baik, suhu 40, semua indikator normal.
def rec(sensor_ok, temp_c, power_led, link_led, ping_ok, auth_ok, id="T"):
    return {"id": id, "sensor_ok": sensor_ok, "temp_c": temp_c, "power_led": power_led,
            "link_led": link_led, "ping_ok": ping_ok, "auth_ok": auth_ok}


# Mengubah data uji menjadi teks ringkas untuk kolom 'Input' pada tabel bukti. !r menampilkan nilai apa adanya (mis. None atau teks dengan tanda kutip).
def fmt_input(r) -> str:
    return (f"sensor={r['sensor_ok']!r}, suhu={r['temp_c']!r}, power={r['power_led']!r}, "
            f"link={r['link_led']!r}, ping={r['ping_ok']!r}, auth={r['auth_ok']!r}")


# Result = hasil satu tes: ID, kategori, input, expected, actual, dan alasan.
@dataclass
class Result:
    # ID tes, mis. T6
    test_id: str
    # kategori tes
    category: str
    # deskripsi input untuk tabel
    input_text: str
    # hasil yang diharapkan (ditetapkan sebelum tes dijalankan)
    expected: str
    # hasil sebenarnya dari program
    actual: str
    # alasan/penjelasan tes
    reason: str

    # passed: tes LULUS jika hasil sebenarnya sama persis dengan yang diharapkan.
    @property
    def passed(self) -> bool:
        # Perbandingan sederhana expected vs actual.
        return self.expected == self.actual


# ---------------------------------------------------------------------------
# Kasus statis: (id, kategori, record, expected_action, alasan)
# ---------------------------------------------------------------------------
# KASUS STATIS. Setiap entri: (ID, kategori, data uji, aksi yang diharapkan, alasan).
# Urutan argumen rec: sensor_ok, temp_c, power_led, link_led, ping_ok, auth_ok.
STATIC: List[Tuple[str, str, dict, str, str]] = [
    # T1 normal: semua indikator 1 dan suhu aman -> READY.
    ("T1", "normal", rec(1, 40, 1, 1, 1, 1), "READY", "semua indikator 1, suhu aman (R6)"),
    # T2 normal: lampu daya mati -> CHECK_POWER.
    ("T2", "normal", rec(1, 40, 0, 1, 1, 1), "CHECK_POWER", "power_led=0 (R2)"),
    # T3 normal: daya hidup, lampu link mati -> CHECK_CABLE.
    ("T3", "normal", rec(1, 40, 1, 0, 1, 1), "CHECK_CABLE", "daya hidup, link_led=0 (R3)"),
    # T4 normal: link hidup, ping gagal -> DIAG_NETWORK.
    ("T4", "normal", rec(1, 40, 1, 1, 0, 1), "DIAG_NETWORK", "link hidup, ping=0 (R4)"),
    # T5 normal: ping berhasil, autentikasi gagal -> GUIDE_OFFICIAL_LOGIN.
    ("T5", "normal", rec(1, 40, 1, 1, 1, 0), "GUIDE_OFFICIAL_LOGIN", "ping OK, auth=0 (R5)"),
    # T6 boundary: suhu TEPAT 80 harus dianggap bahaya (batas termasuk).
    ("T6", "boundary", rec(1, 80, 1, 1, 1, 1), "STOP_ESCALATE", "suhu tepat 80 dianggap bahaya (R1b)"),
    # T7 boundary: suhu 79.9 sedikit di bawah batas -> masih aman.
    ("T7", "boundary", rec(1, 79.9, 1, 1, 1, 1), "READY", "79.9 < 80, masih aman"),
    # T8 invalid: sensor_ok=0 -> sensor dilaporkan rusak -> berhenti dan eskalasi.
    ("T8", "invalid", rec(0, 40, 1, 1, 1, 1), "STOP_ESCALATE", "sensor_ok=0 -> sensor rusak (R1b)"),
    # T9 invalid: sensor_ok=2 di luar domain 0/1 -> VERIFY_STOP.
    ("T9", "invalid", rec(2, 40, 1, 1, 1, 1), "VERIFY_STOP", "sensor_ok=2 di luar domain 0/1 (R1a)"),
    # T10 invalid: suhu negatif tidak valid -> VERIFY_STOP.
    ("T10", "invalid", rec(1, -10, 1, 1, 1, 1), "VERIFY_STOP", "suhu negatif tidak valid (R1a)"),
    # T11 missing: sensor_ok kosong (None) -> VERIFY_STOP.
    ("T11", "missing/unknown", rec(None, 40, 1, 1, 1, 1), "VERIFY_STOP", "sensor_ok None (R1a)"),
    # T12 missing: temp_c kosong (None) -> VERIFY_STOP.
    ("T12", "missing/unknown", rec(1, None, 1, 1, 1, 1), "VERIFY_STOP", "temp_c None (R1a)"),
    # T13 konflik: suhu 85 sekaligus semua indikator mati; bahaya harus MENANG atas saran perbaikan.
    ("T13", "konflik/prioritas", rec(1, 85, 0, 0, 0, 0), "STOP_ESCALATE",
     "R1b mengalahkan R2; bukan CHECK_POWER"),
    # Kasus tambahan dari P15 (sebagian berasal dari kelemahan yang ditemukan, lalu diperbaiki lewat revisi).
    # --- tambahan P15 ---
    # T16 konflik: suhu 85 (bahaya pasti) walau power_led rusak -> tetap STOP_ESCALATE (bukti revisi).
    ("T16", "konflik/prioritas", rec(1, 85, None, 1, 1, 1), "STOP_ESCALATE",
     "suhu bahaya pasti; indikator lain rusak tidak boleh menurunkan jadi VERIFY_STOP"),
    # T17 konflik: sensor_ok=0 (rusak pasti) walau suhu None -> tetap STOP_ESCALATE.
    ("T17", "konflik/prioritas", rec(0, None, 1, 1, 1, 1), "STOP_ESCALATE",
     "sensor_ok=0 pasti rusak; suhu None tidak mengubah keputusan"),
    # T18 konflik: sensor_ok=0 walau ping_ok None -> tetap STOP_ESCALATE.
    ("T18", "konflik/prioritas", rec(0, 40, 1, 1, None, 1), "STOP_ESCALATE",
     "sensor_ok=0 pasti rusak; ping_ok None tidak relevan"),
    # T19 missing: indikator kosong pada suhu aman -> VERIFY_STOP (tidak menebak).
    ("T19", "missing/unknown", rec(1, 40, 1, 1, None, 1), "VERIFY_STOP",
     "indikator None pada suhu aman -> minta verifikasi"),
    # T20 invalid: power_led=2 di luar domain.
    ("T20", "invalid", rec(1, 40, 2, 1, 1, 1), "VERIFY_STOP", "power_led=2 di luar domain"),
    # T21 invalid: nilai True/False (bool) bukan 0/1 yang sah.
    ("T21", "invalid", rec(True, 40, 1, 1, 1, 1), "VERIFY_STOP", "bool bukan 0/1 (tipe salah)"),
    # T22 invalid: teks '1' tidak boleh diam-diam dianggap angka 1.
    ("T22", "invalid", rec("1", 40, 1, 1, 1, 1), "VERIFY_STOP", "string '1' tidak dipaksa jadi angka"),
    # T23 invalid: suhu NaN (bukan angka).
    ("T23", "invalid", rec(1, float("nan"), 1, 1, 1, 1), "VERIFY_STOP", "suhu NaN tidak valid"),
    # T24 invalid: suhu berupa teks 'panas'.
    ("T24", "invalid", rec(1, "panas", 1, 1, 1, 1), "VERIFY_STOP", "suhu bukan angka"),
    # T25 konflik: banyak indikator gagal sekaligus -> pilih masalah paling awal/prioritas tertinggi (daya).
    ("T25", "konflik/prioritas", rec(1, 40, 0, 1, 0, 0), "CHECK_POWER",
     "banyak gangguan: yang paling awal (daya) diprioritaskan"),
    # T26 boundary: suhu 0 adalah batas bawah yang masih valid.
    ("T26", "boundary", rec(1, 0, 1, 1, 1, 1), "READY", "suhu 0 (batas bawah valid)"),
    # T27 limitasi: sensor tidak diketahui + suhu 95 -> suhu tidak dipercaya, sistem tetap berhenti (keterbatasan yang dicatat).
    ("T27", "limitasi", rec(None, 95, 1, 1, 1, 1), "VERIFY_STOP",
     "sensor status tidak diketahui -> suhu 95 tidak dipercaya; tetap berhenti (limitasi tercatat)"),
]


# Menjalankan seluruh kasus STATIC dan mengembalikan daftar Result.
def _run_static() -> List[Result]:
    # Wadah hasil.
    out = []
    # Untuk tiap kasus: ambil ID, kategori, data, expected, alasan.
    for tid, cat, r, exp, why in STATIC:
        # Jalankan mesin aturan pada data uji.
        d = diagnose(r)
        # Simpan hasil: expected vs aksi aktual.
        out.append(Result(tid, cat, fmt_input(r), exp, d.action, why))
    # Kembalikan semua hasil.
    return out


# ---------------------------------------------------------------------------
# Kasus dinamis
# ---------------------------------------------------------------------------
# T14 (gangguan): D3 disarankan CHECK_CABLE, tetapi link_led tetap 0 setelah dicek.
# Harapan: FOLLOW_UP lalu ESCALATE_TECH (tidak pernah READY).
def t14() -> Result:
    """Gangguan: D3 disarankan CHECK_CABLE, link_led tetap 0 -> FOLLOW_UP -> ESCALATE_TECH."""
    # Data perangkat D3: daya hidup, link mati, ping dan auth gagal.
    d3 = rec(1, 39, 1, 0, 0, 0, id="D3")
    # Buka kasus untuk D3 (batas percobaan default = 1).
    case = open_case(d3)
    # Catat saran pertama (harus CHECK_CABLE).
    first = case.action
    # Simulasi laporan petugas: link_led masih 0 (saran gagal).
    monitor_feedback(case, {"link_led": 0})
    # Susun urutan state yang dilalui dari audit log (mis. VALIDATED -> RECOMMENDED -> FOLLOW_UP -> ESCALATE_TECH).
    visited = " -> ".join(line.split("->")[1].split("|")[0].strip() for line in case.audit_log[1:])
    # Teks hasil aktual: saran pertama, jalur state, dan state akhir.
    actual = f"{first}; {visited}; state akhir {case.state}"
    # Syarat lulus: saran pertama CHECK_CABLE, state akhir ESCALATE_TECH, sempat FOLLOW_UP, dan tidak READY.
    ok = first == "CHECK_CABLE" and case.state == S_ESCALATE_TECH and \
        S_FOLLOW_UP in case.audit_log[-2] and case.state != S_READY
    # Bungkus ke Result; jika syarat tidak terpenuhi diberi awalan SALAH.
    return Result("T14", "gangguan", "D3 + feedback link_led tetap 0 (MAX_ATTEMPT=1)",
                  "CHECK_CABLE; VALIDATED -> RECOMMENDED -> FOLLOW_UP -> ESCALATE_TECH; state akhir ESCALATE_TECH",
                  actual if ok else "SALAH: " + actual,
                  "feedback gagal dicatat, batas percobaan tercapai, eskalasi")


# T15 (normal): dataset awal D1-D6 dari CSV (termasuk BOM + CRLF) harus menghasilkan keputusan sama dengan worked example P14.
def t15() -> Result:
    # Baca CSV.
    recs = load_records(os.path.join(DATA, "K05_DEVICE_HELP.csv"))
    # Bentuk {id: aksi hasil program}.
    got = {r["id"]: diagnose(r).action for r in recs}
    # Bandingkan seluruh dictionary hasil dengan yang diharapkan.
    ok = got == EXPECTED_P14
    # Bungkus ke Result.
    return Result("T15", "normal", "dataset awal D1-D6 dari CSV (BOM+CRLF)",
                  "; ".join(f"{k}={v}" for k, v in EXPECTED_P14.items()),
                  "; ".join(f"{k}={v}" for k, v in got.items()),
                  "6/6 sesuai worked example P14" if ok else "ada yang berbeda")


# T28 (determinisme): input yang sama dijalankan 100 kali harus selalu menghasilkan aksi dan trace yang identik (tidak ada keacakan).
def t28() -> Result:
    """Determinisme: input sama 100x -> action dan trace identik."""
    # Data uji.
    r = rec(1, 40, 1, 0, 1, 1)
    # Hasil acuan.
    first = diagnose(r)
    # True jika SEMUA 100 pengulangan sama persis dengan hasil acuan (aksi dan urutan trace).
    same = all(diagnose(r).action == first.action and
               [(s.rule_id, s.matched) for s in diagnose(r).trace] ==
               [(s.rule_id, s.matched) for s in first.trace] for _ in range(100))
    # Bungkus ke Result.
    return Result("T28", "normal", "input yang sama dijalankan 100x", "action & trace identik",
                  "action & trace identik" if same else "BERBEDA", "tidak ada keacakan/state tersembunyi")


# T29: keputusan TIDAK boleh di-hard-code per ID. Ganti ID jadi X-900.., balik urutan data,
# lalu pastikan keputusan tetap mengikuti fakta; dan source engine.py tidak memuat literal ID D1-D6.
def t29() -> Result:
    """Tidak di-hard-code per ID: ganti ID, urutan, dan ID tak dikenal -> keputusan mengikuti fakta."""
    # Baca dataset awal.
    recs = load_records(os.path.join(DATA, "K05_DEVICE_HELP.csv"))
    # Wadah (ID asli, aksi hasil).
    shuffled = []
    # Telusuri data dalam urutan terbalik; enumerate memberi nomor urut i.
    for i, r in enumerate(reversed(recs)):
        # Salin data agar data asli tidak berubah.
        r2 = dict(r)
        # Ganti ID menjadi ID asing.
        r2["id"] = f"X-{900 + i}"
        # Simpan pasangan (ID asli, aksi hasil diagnosis dengan ID baru).
        shuffled.append((r["id"], diagnose(r2).action))
    # Pastikan setiap aksi tetap sama dengan expected untuk ID aslinya.
    ok = all(EXPECTED_P14[orig] == act for orig, act in shuffled)
    # Baca isi file engine.py sebagai teks.
    src = open(os.path.join(os.path.dirname(__file__), "..", "device_help", "engine.py"),
               encoding="utf-8").read()
    # Cari pola kutipan + huruf D + angka (mis. literal D1) di source engine.py. Jika tidak ketemu (None), berarti bersih dari hard-code ID.
    no_ids = re.search(r"""['"]D\d+['"]""", src) is None
    # Bungkus ke Result.
    return Result("T29", "konflik/prioritas", "ID diganti X-900.., urutan dibalik; cek source tanpa 'D1'..'D6'",
                  "sama; tidak ada literal ID",
                  "sama; tidak ada literal ID" if ok and no_ids else "TERGANTUNG ID",
                  "keputusan berasal dari fakta, bukan ID")


# Pola regex: kata kerja meminta (kirim, berikan, masukkan, ...) diikuti kata kredensial (password, kata sandi, token, pin). Dipakai untuk memastikan sistem tidak pernah meminta kredensial.
_REQUEST_PATTERN = re.compile(
    r"\b(kirim|kirimkan|berikan|masukkan|sebutkan|ketik|ketikkan|bagikan|unggah)\b[^.]*"
    r"\b(password|kata sandi|sandi|token|pin)\b", re.IGNORECASE)
# Pola regex: kalimat yang menyalahkan pengguna (mis. 'kesalahan Anda', 'ceroboh').
_BLAME_PATTERN = re.compile(r"(kesalahan (anda|kamu|pengguna)|anda salah|kamu salah|salah pengguna|lalai|ceroboh)",
                            re.IGNORECASE)


# T30 (etika/privasi): periksa ketujuh teks saran; tidak boleh ada yang memuat pola meminta kredensial atau menyalahkan.
def t30() -> Result:
    # Kumpulkan aksi yang teks sarannya melanggar.
    bad = [a for a, text in ADVICE.items() if _REQUEST_PATTERN.search(text) or _BLAME_PATTERN.search(text)]
    # Bungkus ke Result.
    return Result("T30", "etika/privasi", "seluruh 7 teks saran diperiksa pola 'minta kredensial' & 'menyalahkan'",
                  "tidak ada",
                  "tidak ada" if not bad else f"MELANGGAR: {bad}",
                  "kontrol risiko K3 & K4")


# T31: MAX_ATTEMPT=2 -> gagal pertama FOLLOW_UP, gagal kedua baru ESCALATE_TECH.
def t31() -> Result:
    """MAX_ATTEMPT=2: gagal pertama FOLLOW_UP, gagal kedua ESCALATE_TECH."""
    # Buka kasus D3 dengan batas percobaan 2.
    case = open_case(rec(1, 39, 1, 0, 0, 0, id="D3"), max_attempt=2)
    # Gagal pertama.
    monitor_feedback(case, {"link_led": 0})
    # Catat state setelah gagal pertama.
    s1 = case.state
    # Gagal kedua.
    monitor_feedback(case, {"link_led": 0})
    # Catat state setelah gagal kedua.
    s2 = case.state
    # Bungkus ke Result.
    return Result("T31", "gangguan", "D3, MAX_ATTEMPT=2, link_led tetap 0 dua kali",
                  "FOLLOW_UP lalu ESCALATE_TECH", f"{s1} lalu {s2}", "parameter percobaan berfungsi")


# T32 (pemulihan): kabel diperbaiki -> langkah maju ke DIAG_NETWORK dan hitungan gagal di-reset ke 0.
def t32() -> Result:
    """Kabel diperbaiki -> langkah maju ke DIAG_NETWORK, attempt_count di-reset."""
    # Buka kasus D3 (batas percobaan 2).
    case = open_case(rec(1, 39, 1, 0, 0, 0, id="D3"), max_attempt=2)
    # Gagal sekali (hitungan gagal naik).
    monitor_feedback(case, {"link_led": 0})
    # Kabel pulih (link_led=1); ping masih 0 -> saran berubah ke DIAG_NETWORK.
    monitor_feedback(case, {"link_led": 1})
    # Rangkum state, saran terakhir, dan hitungan gagal.
    actual = f"{case.state}/{case.action}/attempt={case.attempt_count}"
    # Bungkus ke Result; ini kemajuan langkah, bukan READY.
    return Result("T32", "gangguan", "D3: gagal sekali, lalu link_led=1 (ping masih 0)",
                  "RECOMMENDED/DIAG_NETWORK/attempt=0", actual, "kemajuan langkah, bukan READY")


# T33: setelah CHECK_CABLE petugas melapor link_led=1 dan semua indikator lain normal -> READY.
def t33() -> Result:
    # Kasus awal: hanya link mati, indikator lain normal.
    case = open_case(rec(1, 39, 1, 0, 1, 1, id="D3"), max_attempt=2)
    # Link pulih -> semua normal.
    monitor_feedback(case, {"link_led": 1})
    # READY hanya jika seluruh pembacaan normal.
    return Result("T33", "gangguan", "setelah CHECK_CABLE petugas lapor link_led=1 (semua normal)",
                  "READY", case.state, "READY hanya jika semua pembacaan normal")


# T34: bahaya baru muncul (suhu 85) di tengah proses -> harus STOPPED, bahaya mengalahkan saran lama.
def t34() -> Result:
    # Kasus awal D3.
    case = open_case(rec(1, 39, 1, 0, 0, 0, id="D3"), max_attempt=2)
    # Petugas melapor suhu naik jadi 85.
    monitor_feedback(case, {"temp_c": 85})
    # Bungkus ke Result.
    return Result("T34", "gangguan", "setelah CHECK_CABLE petugas lapor temp_c=85",
                  "STOPPED", case.state, "bahaya baru mengalahkan saran lama")


# T35: sensor mendadak tidak terbaca di tengah proses -> berhenti konservatif (VERIFY_STOP).
def t35() -> Result:
    # Kasus awal D3.
    case = open_case(rec(1, 39, 1, 0, 0, 0, id="D3"), max_attempt=2)
    # sensor_ok menjadi None.
    monitor_feedback(case, {"sensor_ok": None})
    # Bungkus ke Result.
    return Result("T35", "gangguan", "setelah CHECK_CABLE sensor_ok menjadi None",
                  "STOPPED (VERIFY_STOP)", f"{case.state} ({case.action})",
                  "sensor tidak terbaca -> berhenti konservatif")


# T36: setelah berhenti karena bahaya, laporan 'suhu 30' tidak boleh membuka kasus lagi (butuh keputusan manusia).
def t36() -> Result:
    # Kasus awal sudah berbahaya (suhu 85).
    case = open_case(rec(1, 85, 1, 1, 1, 1, id="HOT"))
    # Petugas melapor suhu 30; seharusnya diabaikan.
    monitor_feedback(case, {"temp_c": 30})
    # Bungkus ke Result.
    return Result("T36", "gangguan", "kasus STOP_ESCALATE lalu feedback 'suhu 30'",
                  "tetap STOPPED", "tetap " + case.state,
                  "sistem tidak melanjutkan sendiri setelah berhenti karena bahaya")


# T37 (flapping): saran yang bergonta-ganti tidak boleh berputar tanpa batas; harus berakhir di ESCALATE_TECH karena batas putaran.
def t37() -> Result:
    """Flapping: saran berganti-ganti tidak boleh berputar tanpa batas."""
    # Kasus dengan batas putaran 4.
    case = open_case(rec(1, 39, 1, 0, 1, 1, id="F"), max_attempt=2, max_rounds=4)
    # Urutan laporan yang membuat saran berganti CHECK_POWER <-> CHECK_CABLE terus.
    seq = [{"power_led": 0}, {"power_led": 1, "link_led": 0}, {"power_led": 0}, {"power_led": 1, "link_led": 0}]
    # Kirim laporan satu per satu.
    for s in seq:
        # Proses tiap laporan.
        monitor_feedback(case, s)
    # Bungkus ke Result.
    return Result("T37", "gangguan", "saran berganti CHECK_CABLE<->CHECK_POWER 4 putaran (MAX_ROUNDS=4)",
                  "ESCALATE_TECH", case.state, "batas putaran mencegah saran berulang tanpa akhir")


# T38 (live challenge): batas suhu dapat diubah. Suhu 78 aman pada batas 80, tetapi bahaya pada batas 75.
def t38() -> Result:
    """Parameter live challenge: batas suhu diubah."""
    # Data uji suhu 78.
    r = rec(1, 78, 1, 1, 1, 1)
    # a = aksi dengan batas default, b = aksi dengan batas 75.
    a, b = diagnose(r).action, diagnose(r, temp_limit=75).action
    # Bungkus ke Result.
    return Result("T38", "boundary", "suhu 78; batas default 80 vs batas 75",
                  "READY lalu STOP_ESCALATE", f"{a} lalu {b}", "batas suhu dapat dikonfigurasi")


# T39 (loader): token None/kosong/unknown/teks asing harus menjadi data tidak valid -> VERIFY_STOP; BOM dan CRLF terbaca.
def t39() -> Result:
    """Loader: token None/kosong/unknown -> None -> VERIFY_STOP; BOM & CRLF dibaca."""
    # Isi CSV uji buatan: ada BOM di awal, akhir baris CRLF, dan 4 baris dengan nilai bermasalah (None, kosong, unknown, abc).
    content = ("\ufeffid,sensor_ok,temp_c,power_led,link_led,ping_ok,auth_ok\r\n"
               "A,None,40,1,1,1,1\r\nB,1,,1,1,1,1\r\nC,1,40,unknown,1,1,1\r\nD,1,abc,1,1,1,1\r\n")
    # Tulis isi tersebut ke file sementara agar bisa diuji lewat load_records().
    with tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8", newline="") as fh:
        # Isi file.
        fh.write(content)
        # Simpan lokasi file.
        path = fh.name
    # Baca dan diagnosis semua baris dalam try..finally supaya file sementara PASTI terhapus.
    try:
        # Aksi untuk tiap baris (semuanya diharapkan VERIFY_STOP).
        acts = [diagnose(r).action for r in load_records(path)]
    # Selalu dijalankan, ada error atau tidak.
    finally:
        # Hapus file sementara.
        os.unlink(path)
    # Bungkus ke Result.
    return Result("T39", "missing/unknown", "CSV dengan None, kosong, unknown, dan 'abc'",
                  " ".join(["VERIFY_STOP"] * 4), " ".join(acts), "tidak ada nilai yang dipaksa jadi benar")


# Daftar semua fungsi tes dinamis.
DYNAMIC: List[Callable[[], Result]] = [t14, t15, t28, t29, t30, t31, t32, t33, t34, t35, t36, t37, t38, t39]


# Menjalankan semua tes (statis + dinamis) dan mengembalikan hasilnya terurut menurut nomor tes.
def run_all() -> List[Result]:
    # Gabungkan hasil tes statis dengan hasil setiap fungsi dinamis.
    results = _run_static() + [fn() for fn in DYNAMIC]

    # Fungsi pengurut: ambil angka dari ID (mis. T14 -> 14) agar urutan T2 < T10 benar secara numerik.
    def key(r: Result):
        # Buang huruf T lalu ubah sisanya ke bilangan bulat.
        return int(r.test_id[1:])
    # Kembalikan hasil terurut.
    return sorted(results, key=key)


# Membandingkan engine dengan baseline sederhana pada seluruh kasus statis.
# Mengembalikan: baris detail, jumlah benar engine, jumlah benar baseline, total kasus.
def baseline_comparison() -> Tuple[List[Tuple[str, str, str, str]], int, int, int]:
    """Bandingkan engine vs baseline sederhana pada kasus statis."""
    # Wadah dan penghitung.
    rows, eng_ok, base_ok = [], 0, 0
    # Untuk tiap kasus statis (awalan _ pada variabel = tidak dipakai).
    for tid, _cat, r, exp, _why in STATIC:
        # Aksi dari engine.
        eng = diagnose(r).action
        # Aksi dari baseline.
        base = baseline_decision(r)
        # Tambah hitungan jika engine benar.
        eng_ok += eng == exp
        # Tambah hitungan jika baseline benar.
        base_ok += base == exp
        # Simpan baris perbandingan.
        rows.append((tid, exp, eng, base))
    # Kembalikan semua hasil perbandingan.
    return rows, eng_ok, base_ok, len(STATIC)
