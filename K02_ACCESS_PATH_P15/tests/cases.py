"""Definisi kasus uji. Expected berasal dari P14 (dihitung manual), bukan dari keluaran program.
Data uji selalu turunan CSV asli (salinan di memori yang diubah)."""
from pathlib import Path

from src.search import decide
from src.state import initial_state
from src.validation import DataError, build_graph, read_rows

CSV_PATH = Path(__file__).resolve().parents[1] / "data" / "K02_ACCESS_PATH.csv"


def _graph(changes=None):
    rows = read_rows(CSV_PATH)
    for (a, b), update in (changes or {}).items():
        next(r for r in rows if (r["from"], r["to"]) == (a, b)).update(update)
    return build_graph(rows)


def _run(changes=None, **overrides):
    result = decide({**initial_state(), "path_so_far": [], **overrides}, _graph(changes))
    return result


def _summary(result):
    if result["status"] != "SUCCESS":
        return result["status"]
    return f"{'-'.join(result['path'])}; biaya={result['cost']}; total={result['total_cost']}"


def _bad_header():
    try:
        build_graph([{"dari": "GATE"}])
    except DataError:
        return "DATA_ERROR"
    return "DITERIMA"


BEST = "GATE-B-D-LIB; biaya=8; total=8"
DETOUR = "GATE-A-D-LIB; biaya=9; total=9"

# (ID, kategori, input, expected, fungsi_actual, alasan)
CASES = [
    ("T01", "Normal", "GATE ke LIB, CSV asli", BEST,
     lambda: _summary(_run()), "Biaya legal minimum 3+2+3"),
    ("T02", "Boundary", "Rute biaya 6 lewat A-C (no_stairs=0)", BEST,
     lambda: _summary(_run()), "Biaya lebih murah tidak melewati batas legalitas"),
    ("T03", "Invalid", "posisi=XYZ", "INVALID_INPUT",
     lambda: _summary(_run(position="XYZ")), "Kode simpul tidak dikenal"),
    ("T04", "Missing/unknown", "no_stairs B-D kosong", DETOUR,
     lambda: _summary(_run({("B", "D"): {"no_stairs": ""}})), "Unknown tidak dianggap aman"),
    ("T05", "Konflik/prioritas", "B-D ditutup; rute bertangga 6 tetap termurah", DETOUR,
     lambda: _summary(_run(closed_edges=["B-D"])), "Legalitas dan penutupan di atas biaya"),
    ("T06", "Gangguan", "B-D ditutup, posisi GATE", DETOUR,
     lambda: _summary(_run(closed_edges=[("D", "B")])), "Penutupan berlaku dua arah"),
    ("T07", "Gangguan", "B-D ditutup, posisi B, biaya 3",
     "B-GATE-A-D-LIB; biaya=12; total=15",
     lambda: _summary(_run(position="B", closed_edges=["B-D"], cost_so_far=3,
                           path_so_far=["GATE", "B"])), "Replan dari B; 3 tidak dihapus"),
    ("T08", "Tidak ada rute", "C-LIB dan D-LIB ditutup", "NO_ROUTE",
     lambda: _summary(_run(closed_edges=["C-LIB", "D-LIB"])), "Berhenti, tidak memaksakan rute"),
    ("T09", "Tie-break", "cost A-D diubah 4 menjadi 3 (dua rute = 8)",
     "GATE-A-D-LIB; biaya=8; total=8",
     lambda: _summary(_run({("A", "D"): {"cost": "3"}})), "A sebelum B secara alfabetis"),
    ("T10", "Regresi", "penutupan salah ketik 'BD'", "INVALID_INPUT",
     lambda: _summary(_run(closed_edges=["BD"])), "Penutupan tidak boleh diabaikan diam-diam"),
    ("T11", "Regresi", "cost_so_far=-5", "INVALID_INPUT",
     lambda: _summary(_run(cost_so_far=-5)), "Biaya negatif mustahil"),
    ("T12", "Invalid data", "cost B-D = -2", DETOUR,
     lambda: _summary(_run({("B", "D"): {"cost": "-2"}})), "Record invalid dikarantina"),
    ("T13", "Invalid data", "header CSV salah", "DATA_ERROR",
     _bad_header, "Struktur salah: seluruh proses dihentikan"),
]
