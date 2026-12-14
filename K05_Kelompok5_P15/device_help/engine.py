"""DEVICE-HELP (K05) - rule engine berprioritas untuk troubleshooting perangkat lab.

Metode  : forward chaining dengan resolusi konflik berdasarkan prioritas.
          Fakta (hasil baca diagnostik) dicocokkan dengan bagian IF tiap aturan
          menurut urutan prioritas; aturan pertama yang cocok menembak (THEN) dan
          rantai berhenti. Setiap langkah dicatat sebagai explanation trace.
Batas   : sistem hanya MEREKOMENDASIKAN. Tidak meminta/menyimpan kredensial,
          tidak mereset akun, tidak mengendalikan perangkat.
Dependensi: hanya pustaka standar Python (>= 3.9).

Pemisahan tanggung jawab (Modul 15, soal 3):
  validation     -> validate_record()
  core decision  -> diagnose()  (+ RULES)
  explanation    -> format_decision()
  acting/monitor -> open_case(), monitor_feedback()
"""
# ==================== RINGKASAN FILE ====================
# engine.py adalah INTI sistem DEVICE-HELP (sistem pakar untuk troubleshooting perangkat lab).
# Alur kerjanya secara garis besar:
#   1. validate_record()  : memeriksa apakah data sensor/indikator layak dipercaya
#   2. RULES              : daftar aturan IF-THEN yang diurutkan berdasarkan prioritas
#   3. diagnose()         : mencocokkan data dengan aturan satu per satu mulai dari prioritas
#                           tertinggi; aturan PERTAMA yang cocok = keputusan akhir
#   4. format_decision()  : mengubah keputusan menjadi teks yang mudah dibaca (penjelasan/trace)
#   5. open_case() dan monitor_feedback() : mengelola 'kasus' yang berjalan, yaitu menerima
#                           laporan petugas setelah mencoba saran, lalu memutuskan lanjut/eskalasi
#
# Istilah penting:
#   - forward chaining : mulai dari fakta (data) lalu mencari aturan yang cocok untuk menyimpulkan
#   - trace            : catatan aturan mana saja yang dicek (cocok / dilewati) agar keputusan
#                        bisa dijelaskan
#   - eskalasi         : menyerahkan kasus ke teknisi manusia
#   - rekomendasi      : sistem hanya menyarankan, tidak mengendalikan perangkat
#
# Baris `from __future__ import annotations` di bawah membuat petunjuk tipe (type hint)
# tidak dievaluasi saat program berjalan, sehingga lebih fleksibel di berbagai versi Python.
from __future__ import annotations

# math: dipakai untuk math.isfinite(), yaitu mengecek angka bukan NaN dan bukan tak hingga (infinity).
import math
# dataclass: dekorator untuk membuat class penyimpan data tanpa menulis __init__ manual.
# field: dipakai untuk memberi nilai awal berupa list kosong yang aman (default_factory).
from dataclasses import dataclass, field
# typing: hanya untuk petunjuk tipe (type hint) agar kode mudah dibaca; tidak memengaruhi hasil program.
from typing import Any, Callable, Dict, List, Optional, Tuple

# ----------------------------------------------------------------------------
# Konstanta kebijakan (fakta statis P14)
# ----------------------------------------------------------------------------
# KONSTANTA KEBIJAKAN: nilai tetap yang dipakai seluruh sistem (huruf besar = konvensi konstanta).
# TEMP_LIMIT_C : batas suhu berbahaya dalam derajat Celsius. Suhu sama dengan atau lebih dari ini dianggap bahaya.
TEMP_LIMIT_C = 80.0   # suhu >= batas ini berbahaya (tepat 80 = berbahaya)
# MAX_ATTEMPT : berapa kali SARAN YANG SAMA boleh gagal berturut-turut sebelum kasus dieskalasi ke teknisi.
# Nilai 1 berarti satu kali gagal langsung eskalasi.
MAX_ATTEMPT = 1       # percobaan gagal per langkah saran sebelum eskalasi (asumsi P14)
# MAX_ROUNDS : batas TOTAL putaran feedback petugas (apa pun hasilnya).
# Mencegah sistem memberi saran bolak-balik tanpa akhir.
MAX_ROUNDS = 5        # batas total putaran feedback (cegah saran berputar tanpa akhir)

# Aksi / rekomendasi
# DAFTAR AKSI (hasil keputusan). Disimpan sebagai konstanta string supaya tidak salah ketik di tempat lain.
#   STOP_ESCALATE        : bahaya pasti (sensor rusak / suhu terlalu tinggi) -> berhenti, serahkan ke teknisi
#   VERIFY_STOP          : data tidak bisa dipercaya (kosong / salah tipe / di luar rentang) -> berhenti, minta data baru
#   CHECK_POWER          : saran memeriksa sumber listrik / kabel daya
#   CHECK_CABLE          : saran memeriksa kabel LAN / port jaringan
#   DIAG_NETWORK         : saran diagnosis jaringan (IP, gateway, switch)
#   GUIDE_OFFICIAL_LOGIN : arahkan pengguna ke prosedur login resmi
#   READY                : semua pemeriksaan lolos, perangkat dinilai siap (tetap sekadar rekomendasi)
STOP_ESCALATE = "STOP_ESCALATE"
VERIFY_STOP = "VERIFY_STOP"
CHECK_POWER = "CHECK_POWER"
CHECK_CABLE = "CHECK_CABLE"
DIAG_NETWORK = "DIAG_NETWORK"
GUIDE_OFFICIAL_LOGIN = "GUIDE_OFFICIAL_LOGIN"
READY = "READY"

# State kasus (P14, bagian 3B)
# STATE (status) sebuah kasus selama diproses:
#   UNVERIFIED    : data baru diterima, belum divalidasi
#   VALIDATED     : data lolos validasi
#   STOPPED       : berhenti (bahaya atau data tidak valid), perlu tindakan manusia
#   RECOMMENDED   : sistem sudah memberi saran langkah dan menunggu laporan petugas
#   FOLLOW_UP     : saran sudah dicoba tetapi masih gagal, kasus ditindaklanjuti
#   ESCALATE_TECH : sudah diteruskan ke teknisi
#   READY         : semua indikator normal
S_UNVERIFIED = "UNVERIFIED"
S_VALIDATED = "VALIDATED"
S_STOPPED = "STOPPED"
S_RECOMMENDED = "RECOMMENDED"
S_FOLLOW_UP = "FOLLOW_UP"
S_ESCALATE_TECH = "ESCALATE_TECH"
S_READY = "READY"

# Peta (dictionary) dari AKSI ke STATE kasus: setelah suatu aksi diputuskan,
# kasus otomatis berpindah ke state pasangannya di sini.
ACTION_TO_STATE = {
    STOP_ESCALATE: S_STOPPED,
    VERIFY_STOP: S_STOPPED,
    CHECK_POWER: S_RECOMMENDED,
    CHECK_CABLE: S_RECOMMENDED,
    DIAG_NETWORK: S_RECOMMENDED,
    GUIDE_OFFICIAL_LOGIN: S_RECOMMENDED,
    READY: S_READY,
}

# Pengelompokan nama field data (tuple = daftar yang tidak bisa diubah):
#   CRITICAL_FIELDS  : field kritis untuk keselamatan (status sensor dan suhu)
CRITICAL_FIELDS = ("sensor_ok", "temp_c")
# INDICATOR_FIELDS : indikator diagnostik biasa (lampu daya, lampu link, ping, autentikasi)
INDICATOR_FIELDS = ("power_led", "link_led", "ping_ok", "auth_ok")
# BINARY_FIELDS    : field yang hanya boleh bernilai 0 atau 1. Tanda koma pada ("sensor_ok",) membuat tuple satu elemen,
# lalu '+' menggabungkannya dengan INDICATOR_FIELDS.
BINARY_FIELDS = ("sensor_ok",) + INDICATOR_FIELDS
# REQUIRED_FIELDS  : semua field yang WAJIB ada pada setiap data perangkat (dipakai validasi dan loader).
REQUIRED_FIELDS = CRITICAL_FIELDS + INDICATOR_FIELDS

# Kamus teks saran untuk petugas, satu teks per aksi. Perhatikan: tidak ada teks yang meminta
# password/token atau menyalahkan pengguna (diperiksa oleh tes T30).
ADVICE = {
    STOP_ESCALATE: ("BERHENTI. Jangan lanjutkan diagnosis atau menyalakan perangkat; "
                    "eskalasikan ke teknisi."),
    VERIFY_STOP: ("BERHENTI sementara. Data tidak dapat dipercaya; verifikasi pembacaan "
                  "sensor/indikator lalu masukkan data baru. Sistem tidak menebak nilai."),
    CHECK_POWER: ("Periksa sumber listrik dan kabel daya perangkat, lalu laporkan hasilnya."),
    CHECK_CABLE: ("Periksa kabel LAN dan port jaringan perangkat, lalu laporkan hasilnya."),
    DIAG_NETWORK: ("Lakukan diagnosis jaringan sesuai prosedur lab "
                   "(alamat IP, gateway, switch), lalu laporkan hasilnya."),
    GUIDE_OFFICIAL_LOGIN: ("Arahkan pengguna ke prosedur login resmi kampus atau helpdesk resmi. "
                           "Sistem ini tidak meminta, menyimpan, atau mengubah kata sandi/token."),
    READY: ("Seluruh pemeriksaan lolos; perangkat dinilai siap dipakai. "
            "Ini rekomendasi, petugas tetap memverifikasi."),
}


# ----------------------------------------------------------------------------
# 1. VALIDASI  (tidak pernah memaksa data salah menjadi benar)
# ----------------------------------------------------------------------------
# BAGIAN 1 - VALIDASI.
# Issue = satu temuan masalah pada data. frozen=True artinya objek tidak bisa diubah setelah dibuat.
@dataclass(frozen=True)
class Issue:
    # nama field yang bermasalah, mis. temp_c
    field: str
    kind: str      # "missing" | "type" | "range"
    # penjelasan masalah dalam kalimat yang bisa dibaca manusia
    detail: str

    # Menentukan bagaimana Issue ditampilkan sebagai teks saat di-print atau digabung string.
    def __str__(self) -> str:
        return f"{self.field}: {self.detail}"


# Fungsi pembantu (awalan _ = untuk pemakaian internal file ini).
# Memeriksa field biner (hanya boleh 0 atau 1). Mengembalikan Issue jika bermasalah, atau None jika baik.
def _check_binary(name: str, value: Any) -> Optional[Issue]:
    # Nilai kosong -> dilaporkan sebagai masalah jenis 'missing' (sistem tidak menebak nilai).
    if value is None:
        return Issue(name, "missing", "nilai kosong/None")
    # Harus bilangan bulat. Di Python, True/False secara teknis adalah int (True == 1), maka bool ditolak
    # secara eksplisit. String seperti '1' juga ditolak (tidak dipaksa menjadi angka).
    if isinstance(value, bool) or not isinstance(value, int):
        return Issue(name, "type", f"harus bilangan bulat 0/1, diterima {value!r}")
    # Bilangan bulat tetapi di luar domain 0/1, misalnya 2 -> masalah jenis 'range'.
    if value not in (0, 1):
        return Issue(name, "range", f"harus 0 atau 1, diterima {value!r}")
    # Lolos semua pemeriksaan -> tidak ada masalah (None).
    return None


# Memeriksa field suhu (boleh bilangan bulat atau desimal). Mengembalikan Issue atau None.
def _check_temp(name: str, value: Any) -> Optional[Issue]:
    # Suhu kosong -> 'missing'.
    if value is None:
        return Issue(name, "missing", "nilai kosong/None")
    # Harus angka (int atau float). bool dan teks seperti 'panas' ditolak.
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return Issue(name, "type", f"harus angka, diterima {value!r}")
    # Menolak NaN (bukan angka) dan infinity (tak hingga).
    if not math.isfinite(value):
        return Issue(name, "range", f"bukan bilangan terhingga ({value!r})")
    # Suhu negatif dianggap tidak valid pada konteks perangkat lab ini.
    if value < 0:
        return Issue(name, "range", f"suhu negatif dianggap tidak valid ({value!r})")
    # Suhu valid -> tidak ada masalah.
    return None


# ValidationResult = hasil validasi satu data: berisi daftar semua Issue yang ditemukan (kosong = data valid).
@dataclass
class ValidationResult:
    # daftar masalah; boleh kosong
    issues: List[Issue]

    # ok: @property membuat method bisa dipakai seperti atribut, mis. hasil.ok tanpa tanda kurung.
    @property
    def ok(self) -> bool:
        # True jika daftar masalah kosong (data valid), False jika ada masalah.
        return not self.issues

    # invalid_fields: mengumpulkan NAMA field yang bermasalah dalam bentuk set (kumpulan tanpa duplikat). Dipakai oleh aturan.
    @property
    def invalid_fields(self) -> set:
        # set comprehension: ambil nama field dari setiap Issue.
        return {i.field for i in self.issues}

    # status(): method biasa (dipanggil dengan kurung). Teks ringkas status validasi, 'VALID' atau 'INVALID (daftar masalah)'. Dipakai saat mencetak penjelasan.
    def status(self) -> str:
        return "VALID" if self.ok else "INVALID (" + "; ".join(str(i) for i in self.issues) + ")"


# FUNGSI VALIDASI UTAMA: memeriksa setiap field wajib pada satu data perangkat.
# Tidak pernah memperbaiki/mengubah data; hanya melaporkan masalah.
def validate_record(record: Dict[str, Any]) -> ValidationResult:
    """Periksa tipe/rentang/None setiap field wajib. Field yang tidak ada = missing."""
    # Wadah untuk semua masalah yang ditemukan.
    issues: List[Issue] = []
    # Periksa setiap field wajib satu per satu.
    for name in REQUIRED_FIELDS:
        # Ambil nilai field. .get() mengembalikan None bila kunci tidak ada, sehingga field hilang tercatat 'missing'.
        value = record.get(name)
        # Pilih pemeriksa yang sesuai: suhu memakai _check_temp, sisanya (biner) memakai _check_binary.
        issue = _check_temp(name, value) if name == "temp_c" else _check_binary(name, value)
        # Jika ada masalah, simpan ke daftar.
        if issue:
            issues.append(issue)
    # Kembalikan hasil validasi lengkap.
    return ValidationResult(issues)


# ----------------------------------------------------------------------------
# 2. ATURAN (basis pengetahuan) - berdasarkan prioritas, bukan berdasarkan ID
# ----------------------------------------------------------------------------
# BAGIAN 2 - ATURAN (basis pengetahuan).
# Context = 'papan data' yang dibaca oleh setiap aturan saat dicocokkan.
@dataclass
class Context:
    # fakta/pembacaan perangkat (nilai tiap field wajib)
    facts: Dict[str, Any]
    # hasil validasi, supaya aturan tahu field mana yang tidak valid
    validation: ValidationResult
    # batas suhu yang berlaku untuk kasus ini (bisa diubah lewat parameter)
    temp_limit: float


# True jika field tersebut LOLOS validasi (tidak ada di daftar field bermasalah).
def _valid(ctx: Context, name: str) -> bool:
    # Field valid = namanya tidak ada pada kumpulan field bermasalah.
    return name not in ctx.validation.invalid_fields


# True jika field valid DAN nilainya persis sama dengan yang ditanyakan.
# Penting: field tidak valid tidak pernah dianggap 'sama' dengan nilai apa pun, sehingga data rusak tidak dipakai menyimpulkan.
def _is(ctx: Context, name: str, value: Any) -> bool:
    return _valid(ctx, name) and ctx.facts.get(name) == value


# Rule = satu aturan IF-THEN. Atribut:
@dataclass(frozen=True)
class Rule:
    # rule_id  : nama aturan (mis. R2) untuk jejak/penjelasan
    rule_id: str
    # priority : angka urutan evaluasi; makin KECIL makin dicek lebih dulu
    priority: int
    # if_text  : deskripsi kondisi IF dalam kalimat (untuk ditampilkan di trace)
    if_text: str
    # uses     : daftar field yang dibaca aturan ini (untuk ditampilkan di trace)
    uses: Tuple[str, ...]
    # when     : fungsi yang menjawab 'apakah kondisi IF terpenuhi?' (True/False)
    when: Callable[[Context], bool]
    # action   : aksi THEN jika aturan cocok
    action: str
    # reason   : fungsi yang menghasilkan kalimat alasan keputusan
    reason: Callable[[Context], str]


# Menggabungkan teks masalah hanya untuk field tertentu (dipakai untuk menyusun alasan VERIFY_STOP).
def _issue_text(ctx: Context, names: Tuple[str, ...]) -> str:
    return "; ".join(str(i) for i in ctx.validation.issues if i.field in names)


# DAFTAR ATURAN (knowledge base). Disusun lalu diurutkan berdasarkan priority (kecil -> besar).
# Urutan ini sangat penting: aturan keselamatan dan validasi dicek lebih dulu daripada saran perbaikan.
# Catatan: 'lambda c: ...' adalah fungsi mini satu baris; c adalah Context (fakta + hasil validasi).
# Keputusan dibuat berdasarkan FAKTA, bukan berdasarkan ID perangkat (dibuktikan tes T29).
RULES: List[Rule] = sorted([
    # REVISI P15: validasi dipecah. Bahaya yang PASTI (sensor_ok=0 atau suhu >= batas pada
    # data valid) harus menang atas data tidak valid yang tidak relevan (lihat revision/).
    # ATURAN R1b-sensor: JIKA sensor_ok = 0 (sensor melaporkan dirinya rusak)
    # MAKA STOP_ESCALATE. Ini bahaya yang pasti, jadi mengalahkan data lain yang mungkin tidak valid.
    Rule("R1b-sensor", 10, "sensor_ok = 0", ("sensor_ok",),
         lambda c: _is(c, "sensor_ok", 0),
         STOP_ESCALATE,
         lambda c: "sensor_ok=0 (sensor rusak/tidak valid)"),
    # ATURAN R1a-kritis: JIKA sensor_ok atau temp_c tidak valid (kosong/salah tipe/di luar rentang)
    # MAKA VERIFY_STOP. Tanpa data kritis yang andal, sistem tidak boleh menebak, jadi berhenti dan minta verifikasi.
    Rule("R1a-kritis", 20, "sensor_ok atau temp_c None/di luar domain/bukan angka",
         CRITICAL_FIELDS,
         lambda c: not _valid(c, "sensor_ok") or not _valid(c, "temp_c"),
         VERIFY_STOP,
         lambda c: "data kritis tidak valid: " + _issue_text(c, CRITICAL_FIELDS)),
    # ATURAN R1b-temp: JIKA suhu valid dan suhu sama dengan atau di atas batas
    # MAKA STOP_ESCALATE (suhu tepat di batas pun dianggap berbahaya).
    Rule("R1b-temp", 30, "temp_c >= batas suhu", ("temp_c",),
         lambda c: _valid(c, "temp_c") and c.facts["temp_c"] >= c.temp_limit,
         STOP_ESCALATE,
         lambda c: f"temp_c={c.facts['temp_c']} >= batas {c.temp_limit:g} (berbahaya)"),
    # ATURAN R1a-indikator: JIKA salah satu indikator (power/link/ping/auth) tidak valid
    # MAKA VERIFY_STOP. Letaknya SETELAH aturan bahaya agar bahaya pasti tidak tertutup data indikator yang rusak.
    Rule("R1a-indikator", 40, "power/link/ping/auth None/di luar domain", INDICATOR_FIELDS,
         lambda c: any(not _valid(c, f) for f in INDICATOR_FIELDS),
         VERIFY_STOP,
         lambda c: "indikator tidak valid: " + _issue_text(c, INDICATOR_FIELDS)),
    # ATURAN R2: JIKA lampu daya mati (power_led = 0) MAKA CHECK_POWER.
    # Masalah daya diperiksa pertama karena kalau daya mati, indikator lain tidak berarti.
    Rule("R2", 50, "power_led = 0", ("power_led",),
         lambda c: _is(c, "power_led", 0),
         CHECK_POWER,
         lambda c: "power_led=0 (indikator daya mati)"),
    # ATURAN R3: JIKA daya hidup tetapi lampu link mati MAKA CHECK_CABLE (periksa kabel LAN/port).
    Rule("R3", 60, "power_led = 1 AND link_led = 0", ("power_led", "link_led"),
         lambda c: _is(c, "power_led", 1) and _is(c, "link_led", 0),
         CHECK_CABLE,
         lambda c: "daya hidup tetapi link_led=0"),
    # ATURAN R4: JIKA link hidup tetapi ping gagal MAKA DIAG_NETWORK (diagnosis jaringan).
    Rule("R4", 70, "link_led = 1 AND ping_ok = 0", ("link_led", "ping_ok"),
         lambda c: _is(c, "link_led", 1) and _is(c, "ping_ok", 0),
         DIAG_NETWORK,
         lambda c: "link hidup tetapi ping_ok=0"),
    # ATURAN R5: JIKA ping berhasil tetapi autentikasi gagal MAKA GUIDE_OFFICIAL_LOGIN (arahkan ke prosedur login resmi).
    Rule("R5", 80, "ping_ok = 1 AND auth_ok = 0", ("ping_ok", "auth_ok"),
         lambda c: _is(c, "ping_ok", 1) and _is(c, "auth_ok", 0),
         GUIDE_OFFICIAL_LOGIN,
         lambda c: "ping OK tetapi auth_ok=0"),
    # ATURAN R6: JIKA semua indikator bernilai 1 (dan aturan bahaya tidak cocok sebelumnya, jadi suhu di bawah batas)
    # MAKA READY. Karena aturan ini terakhir, READY hanya keluar jika tidak ada aturan lain yang cocok.
    Rule("R6", 90, "data valid, suhu < batas, semua indikator = 1", INDICATOR_FIELDS,
         lambda c: all(_is(c, f, 1) for f in INDICATOR_FIELDS),
         READY,
         lambda c: "semua indikator = 1 dan suhu di bawah batas"),
# Urutkan seluruh aturan berdasarkan priority. key=lambda r: r.priority artinya 'urutkan menurut atribut priority'.
], key=lambda r: r.priority)


# ----------------------------------------------------------------------------
# 3. KEPUTUSAN INTI: state (record) -> Decision. Tidak ada percabangan per ID.
# ----------------------------------------------------------------------------
# BAGIAN 3 - KEPUTUSAN INTI.
# TraceStep = satu baris catatan jejak: aturan mana yang dicek dan apakah cocok.
@dataclass
class TraceStep:
    # nama aturan yang dicek
    rule_id: str
    # deskripsi kondisi IF aturan tersebut
    if_text: str
    # True jika kondisi terpenuhi (aturan 'menembak'), False jika dilewati
    matched: bool
    # nilai field yang dibaca aturan tersebut, dalam bentuk teks
    facts: str


# Decision = hasil lengkap diagnosis untuk satu perangkat.
@dataclass
class Decision:
    # ID perangkat (hanya label; TIDAK dipakai untuk memutuskan)
    device_id: str
    # aksi yang direkomendasikan
    action: str
    # state kasus hasil keputusan ini
    state: str
    # aturan yang menghasilkan keputusan
    rule_id: str
    # alasan keputusan
    reason: str
    # teks saran untuk petugas
    advice: str
    # seluruh jejak aturan yang dicek sampai aturan yang cocok
    trace: List[TraceStep]
    # hasil validasi data
    validation: ValidationResult
    # catatan tambahan (mis. data lain juga bermasalah). field(default_factory=list) membuat list kosong baru untuk tiap objek.
    notes: List[str] = field(default_factory=list)


# FUNGSI INTI: menerima satu data perangkat, mengembalikan Decision.
# Tanda * pada parameter membuat temp_limit hanya bisa diberikan dengan nama (keyword-only).
def diagnose(record: Dict[str, Any], *, temp_limit: float = TEMP_LIMIT_C) -> Decision:
    # Validasi PARAMETER batas suhu: harus angka terhingga dan lebih dari 0. Jika tidak, hentikan dengan ValueError
    # (ini kesalahan pemrograman/pemakaian, bukan kesalahan data perangkat).
    if isinstance(temp_limit, bool) or not isinstance(temp_limit, (int, float)) \
            or not math.isfinite(temp_limit) or temp_limit <= 0:
        raise ValueError(f"temp_limit tidak valid: {temp_limit!r}")
    # Langkah 1: validasi data perangkat.
    validation = validate_record(record)
    # Langkah 2: bungkus fakta + hasil validasi + batas suhu menjadi satu objek Context untuk dibaca aturan.
    ctx = Context(facts={k: record.get(k) for k in REQUIRED_FIELDS},
                  validation=validation, temp_limit=temp_limit)
    # Ambil ID untuk label. Jika kosong, pakai '(tanpa-id)'.
    device_id = str(record.get("id") or "(tanpa-id)")
    # Wadah catatan jejak (explanation trace).
    trace: List[TraceStep] = []
    # Langkah 3 (forward chaining): cek aturan satu per satu dari prioritas tertinggi.
    for rule in RULES:
        # Jalankan kondisi IF aturan ini pada data. Hasilnya True/False.
        matched = bool(rule.when(ctx))
        # Catat ke jejak: aturan ini dicek, cocok atau tidak, dan nilai field yang dibaca.
        trace.append(TraceStep(rule.rule_id, rule.if_text, matched,
                               ", ".join(f"{f}={ctx.facts.get(f)!r}" for f in rule.uses)))
        # Aturan pertama yang cocok = keputusan akhir; loop langsung berhenti lewat return.
        if matched:
            # Daftar catatan tambahan untuk keputusan ini.
            notes: List[str] = []
            # Jika berhenti karena bahaya pasti tetapi ada data lain yang bermasalah, beri catatan
            # bahwa data lain itu tidak dipakai untuk keputusan ini dan perlu diverifikasi setelah teknisi menangani.
            if rule.action == STOP_ESCALATE and not validation.ok:
                notes.append("data lain juga bermasalah (" + "; ".join(str(i) for i in validation.issues)
                             + "); tidak dipakai untuk keputusan ini, verifikasi setelah ditangani teknisi")
            # Kembalikan keputusan: aksi, state (dari ACTION_TO_STATE), aturan, alasan, saran, jejak, validasi, catatan.
            return Decision(device_id, rule.action, ACTION_TO_STATE[rule.action],
                            rule.rule_id, rule.reason(ctx), ADVICE[rule.action],
                            trace, validation, notes)
    # FALLBACK: bagian ini hanya tercapai bila TIDAK ADA aturan yang cocok (seharusnya jarang/tidak terjadi).
    # Pengaman: tidak ada aturan cocok -> berhenti konservatif, jangan menebak.
    # Keputusan konservatif: berhenti dan minta verifikasi.
    return Decision(device_id, VERIFY_STOP, S_STOPPED, "FALLBACK",
                    "tidak ada aturan yang cocok", ADVICE[VERIFY_STOP], trace, validation)


# ----------------------------------------------------------------------------
# 4. EXPLANATION
# ----------------------------------------------------------------------------
# BAGIAN 4 - EXPLANATION.
# Mengubah Decision menjadi teks multi-baris: aksi, validasi, jejak tiap aturan, alasan, saran, catatan.
def format_decision(d: Decision) -> str:
    # Baris judul dan status validasi, plus header trace.
    lines = [f"[{d.device_id}] action={d.action}  state={d.state}  rule={d.rule_id}",
             f"  validasi : {d.validation.status()}",
             "  trace    :"]
    # Tulis satu baris untuk setiap aturan yang pernah dicek.
    for step in d.trace:
        # Penanda: COCOK jika aturan menembak, lewati jika tidak.
        mark = "COCOK " if step.matched else "lewati"
        # Format baris trace. :<14 artinya rata kiri lebar 14 karakter agar kolom rapi.
        lines.append(f"    {step.rule_id:<14} {mark}  IF {step.if_text}  | {step.facts}")
    # Tambahkan baris alasan dan saran.
    lines.append(f"  alasan   : {d.reason}")
    lines.append(f"  saran    : {d.advice}")
    # Tambahkan catatan tambahan (jika ada).
    for note in d.notes:
        lines.append(f"  catatan  : {note}")
    # Gabungkan semua baris menjadi satu teks dengan pemisah baris baru.
    return "\n".join(lines)


# ----------------------------------------------------------------------------
# 5. STATE & FEEDBACK (acting): open_case / monitor_feedback
# ----------------------------------------------------------------------------
# BAGIAN 5 - STATE DAN FEEDBACK.
# Case = satu 'kasus' perangkat yang berjalan dari waktu ke waktu (menyimpan state, riwayat, dan hitungan percobaan).
@dataclass
class Case:
    # data pembacaan terkini (diperbarui saat ada feedback)
    record: Dict[str, Any]
    # ID perangkat
    device_id: str
    # batas suhu untuk kasus ini
    temp_limit: float = TEMP_LIMIT_C
    # batas gagal berturut-turut untuk saran yang sama
    max_attempt: int = MAX_ATTEMPT
    # batas total putaran feedback
    max_rounds: int = MAX_ROUNDS
    # state saat ini; awalnya UNVERIFIED
    state: str = S_UNVERIFIED
    # saran terakhir (Optional = boleh None)
    action: Optional[str] = None       # saran langkah terakhir
    # berapa kali saran yang sama gagal berturut-turut
    attempt_count: int = 0
    # berapa kali feedback sudah diterima
    rounds: int = 0
    # keputusan diagnosis terbaru
    decision: Optional[Decision] = None
    # catatan riwayat perpindahan state (untuk audit/pembuktian)
    audit_log: List[str] = field(default_factory=list)

    # Berpindah ke state baru sekaligus mencatatnya ke audit_log (format: nomor. state lama -> state baru | catatan).
    def _to(self, new_state: str, note: str) -> None:
        # Tambahkan satu baris riwayat.
        self.audit_log.append(f"{len(self.audit_log)}. {self.state} -> {new_state} | {note}")
        # Baru setelah dicatat, state benar-benar diganti.
        self.state = new_state


# MEMBUKA KASUS BARU: diagnosis pertama dari data awal, lalu membuat objek Case dengan state yang sesuai.
def open_case(record: Dict[str, Any], *, temp_limit: float = TEMP_LIMIT_C,
              max_attempt: int = MAX_ATTEMPT, max_rounds: int = MAX_ROUNDS) -> Case:
    # Jalankan diagnosis pada data awal.
    d = diagnose(record, temp_limit=temp_limit)
    # Buat Case. dict(record) menyalin data supaya data asli pemanggil tidak ikut berubah.
    case = Case(dict(record), d.device_id, temp_limit, max_attempt, max_rounds)
    # Catat baris riwayat awal: data diterima, status UNVERIFIED.
    case.audit_log.append(f"0. data diterima, state={S_UNVERIFIED}")
    # Jika validasi lolos, catat transisi UNVERIFIED -> VALIDATED.
    if d.validation.ok:
        # Pindah ke VALIDATED.
        case._to(S_VALIDATED, "validasi lolos")
    # Simpan keputusan dan aksi terakhir pada kasus.
    case.decision = d
    case.action = d.action
    # Pindah ke state hasil keputusan (STOPPED / RECOMMENDED / READY) beserta alasan.
    case._to(d.state, f"{d.rule_id}: {d.reason}")
    # Kembalikan kasus yang sudah siap dipakai.
    return case


# MEMPROSES FEEDBACK PETUGAS: setelah petugas mencoba saran, ia melapor pembacaan baru.
# Fungsi ini mendiagnosis ulang lalu memutuskan: berhenti, selesai (READY), ulangi, atau ganti langkah.
def monitor_feedback(case: Case, readings: Dict[str, Any]) -> Case:
    """Terima laporan petugas setelah mencoba saran. `readings` = pembacaan baru (parsial)."""
    # Jika kasus sudah berhenti/eskalasi/siap, feedback DIABAIKAN. Sistem tidak lanjut sendiri setelah berhenti
    # (contoh: tetap berhenti walau petugas melapor suhu sudah normal; butuh keputusan manusia).
    if case.state in (S_STOPPED, S_ESCALATE_TECH, S_READY):
        # Catat bahwa feedback diabaikan beserta alasannya.
        case.audit_log.append(f"{len(case.audit_log)}. feedback diabaikan: kasus sudah "
                              f"{case.state}; perlu tindakan manusia atau kasus baru")
        # Keluar tanpa mengubah state.
        return case
    # Hitung putaran feedback.
    case.rounds += 1
    # Simpan saran sebelumnya untuk dibandingkan dengan saran baru.
    previous = case.action
    # Gabungkan data lama dengan pembacaan baru (pembacaan baru menimpa nilai lama pada field yang sama).
    case.record = {**case.record, **readings}
    # Diagnosis ulang dengan data terbaru.
    d = diagnose(case.record, temp_limit=case.temp_limit)
    # Simpan keputusan terbaru.
    case.decision = d
    # KASUS A: diagnosis baru menghasilkan berhenti (bahaya baru atau data rusak) -> kasus langsung STOPPED.
    if d.state == S_STOPPED:
        case.action = d.action
        case._to(S_STOPPED, f"feedback memicu {d.rule_id}: {d.reason}")
    # KASUS B: semua indikator normal -> READY (tetap hanya rekomendasi, bukan verifikasi fisik).
    elif d.action == READY:
        case.action = d.action
        case._to(S_READY, "laporan petugas menunjukkan semua indikator normal "
                          "(rekomendasi, bukan verifikasi fisik)")
    # KASUS C: saran SAMA dengan sebelumnya, artinya langkah belum berhasil -> tambah hitungan gagal, status FOLLOW_UP.
    elif d.action == previous:
        # Tambah hitungan gagal untuk saran yang sama.
        case.attempt_count += 1
        case._to(S_FOLLOW_UP, f"feedback gagal: {d.reason}; attempt_count={case.attempt_count}"
                              f"/{case.max_attempt}")
        # Jika sudah mencapai batas percobaan -> eskalasi ke teknisi (tidak dinyatakan selesai).
        if case.attempt_count >= case.max_attempt:
            case._to(S_ESCALATE_TECH, "batas percobaan tercapai; teruskan ke teknisi "
                                      "(tidak dinyatakan selesai)")
    # KASUS D: saran BERUBAH (ada kemajuan, mis. kabel sudah beres lalu masalah bergeser ke jaringan)
    # -> hitungan gagal direset 0 dan status kembali RECOMMENDED dengan langkah baru.
    else:
        case.attempt_count = 0
        case.action = d.action
        case._to(S_RECOMMENDED, f"langkah berubah {previous} -> {d.action}: {d.reason}")
    # PENGAMAN: jika total putaran feedback sudah mencapai batas dan kasus masih berjalan -> eskalasi
    # (mencegah saran bolak-balik tanpa akhir / flapping).
    if case.state in (S_RECOMMENDED, S_FOLLOW_UP) and case.rounds >= case.max_rounds:
        case._to(S_ESCALATE_TECH, f"batas putaran feedback ({case.max_rounds}) tercapai")
    # Kembalikan kasus yang sudah diperbarui.
    return case
