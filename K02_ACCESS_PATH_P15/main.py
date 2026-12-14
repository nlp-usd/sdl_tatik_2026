
"""
ACCESS-PATH P15 (K02)

Sistem pencarian rute aksesibilitas tanpa tangga.

Fungsi utama:
1. Memvalidasi data jalur dari CSV.
2. Menentukan rute dengan Uniform Cost Search (UCS).
3. Memastikan rute memenuhi syarat aksesibilitas.
4. Memantau perubahan kondisi jalur.
5. Melakukan perencanaan ulang jika jalur ditutup.
6. Menguji sistem menggunakan beberapa skenario.

Cara menjalankan:
- Tanpa argumen: menjalankan seluruh bukti dan pengujian.
- Dengan --start: memasukkan posisi awal baru.
"""

import argparse
import csv
import platform
import sys
import time
import unittest
from pathlib import Path

# Mengambil fungsi penjelasan keputusan AI.
from src.explanation import explain

# Mengambil algoritma pencarian dan penyaringan jalur.
from src.search import decide, filter_edges, uniform_cost_search

# Mengambil fungsi pengelolaan state dan perubahan kondisi.
from src.state import close_edge, initial_state, monitor_feedback, move

# Mengambil fungsi validasi data dan pembentukan identitas jalur.
from src.validation import DataError, edge_key, load_graph

# ROOT menunjukkan direktori utama proyek.
ROOT = Path(__file__).resolve().parent

# Folder untuk menyimpan seluruh bukti hasil pengujian.
EVIDENCE = ROOT / "evidence"



# 1. FUNGSI MENYIMPAN BUKTI


def save(name, text):
    """
    Menyimpan hasil proses sistem ke dalam folder evidence.

    Tujuan:
    Agar hasil pencarian, validasi, dan pengujian
    dapat diperiksa kembali sebagai bukti kerja sistem.
    """
    EVIDENCE.mkdir(exist_ok=True)
    (EVIDENCE / name).write_text(text + "\n", encoding="utf-8")

    print(f"\n===== {name} =====\n{text}")


# 2. MENJALANKAN SISTEM AWAL

def initial_run(graph):
    """
    Menjalankan pencarian rute dari kondisi awal.

    Sistem akan:
    1. Membuat state awal.
    2. Mencari rute menggunakan fungsi decide().
    3. Menghitung waktu pencarian.
    4. Memeriksa jalur yang digunakan dan ditolak.
    5. Menyimpan hasil ke file evidence.

    Catatan presentasi:
    Fungsi decide() menjadi pengambil keputusan utama.
    Keputusan tidak ditentukan berdasarkan ID data,
    tetapi berdasarkan kondisi state, aturan aksesibilitas,
    dan biaya perjalanan.
    """

    # Mencatat waktu sebelum proses pencarian.
    started = time.perf_counter()

    # Membuat kondisi awal dan meminta sistem menentukan rute.
    decision = decide(initial_state(), graph)

    # Menghitung waktu yang dibutuhkan dalam milidetik.
    elapsed = (time.perf_counter() - started) * 1000

    # Mengambil seluruh jalur yang benar-benar digunakan.
    used = {
        edge_key(a, b)
        for a, b in zip(
            decision["path"],
            decision["path"][1:]
        )
    }

    # Header untuk laporan validasi dalam format CSV.
    lines = [
        "row,from,to,cost,no_stairs,validasi,keputusan"
    ]

    # Menyimpan alasan setiap jalur yang ditolak.
    reasons = {
        key: f"{rule}: {why}"
        for key, rule, why in decision["rejected"]
    }

    # Memeriksa seluruh data jalur satu per satu.
    for r in graph["records"]:

        key = edge_key(r["from"], r["to"])

        # Menentukan status jalur:
        # Ditolak, digunakan, atau legal tetapi tidak dipilih.
        verdict = reasons.get(
            key,
            "LEGAL - dipakai"
            if key in used
            else "LEGAL - tidak dipakai"
        )

        lines.append(
            f"{r['row']},{r['from']},{r['to']},"
            f"{r['cost']},{r['no_stairs']},"
            f"{r['status']},{verdict}"
        )

    # Menyimpan hasil pemeriksaan seluruh jalur.
    save(
        "record_validation.csv",
        "\n".join(lines)
    )

    # Menyimpan hasil penjelasan keputusan AI dan waktu pencarian.
    save(
        "trace_awal.txt",
        explain(decision)
        + f"\nWaktu pencarian: {elapsed:.3f} ms"
    )



# 3. PEMERIKSA INDEPENDEN (BRUTE FORCE)


def all_simple_paths(adjacency, path, goal, cost=0):
    """
    Menghasilkan seluruh kemungkinan rute sederhana.

    Brute force digunakan sebagai pembanding independen
    untuk memeriksa apakah hasil Uniform Cost Search
    benar-benar menghasilkan rute dengan biaya minimum.

    Rute sederhana berarti tidak mengunjungi node yang sama
    lebih dari satu kali.
    """

    # Jika tujuan sudah tercapai, hasilkan rute dan biayanya.
    if path[-1] == goal:
        yield cost, path
        return

    # Memeriksa setiap tetangga dari posisi sekarang.
    for node, weight in adjacency[path[-1]]:

        # Menghindari pengulangan node.
        if node not in path:

            yield from all_simple_paths(
                adjacency,
                path + [node],
                goal,
                cost + weight
            )



# 4. EVALUASI OPTIMALITAS RUTE


def evaluate(graph):
    """
    Membandingkan hasil pencarian ACCESS-PATH
    dengan seluruh kemungkinan rute menggunakan brute force.

    Pengujian ini bertujuan membuktikan bahwa:
    - Rute yang dipilih legal.
    - Rute memenuhi aturan tanpa tangga.
    - Biaya rute merupakan biaya minimum.
    - Baseline yang mengabaikan aturan aksesibilitas
      dapat menghasilkan rute yang tidak legal.
    """

    # Mengambil jalur yang memenuhi aturan aksesibilitas.
    legal, _, _ = filter_edges(graph, set())

    # Membuat baseline yang tidak mewajibkan jalur tanpa tangga.
    every, _, _ = filter_edges(
        graph,
        set(),
        require_no_stairs=False
    )

    lines = [
        "Seluruh rute legal (brute force):"
    ]

    # Menghitung seluruh rute legal dari GATE menuju LIB.
    routes = sorted(
        all_simple_paths(
            legal,
            ["GATE"],
            "LIB"
        )
    )

    # Menampilkan seluruh kemungkinan rute legal.
    lines += [
        f"  {'-'.join(path)} = {cost}"
        for cost, path in routes
    ]

    # Menghitung rute baseline tanpa kewajiban aturan tanpa tangga.
    base_path, base_cost, _ = uniform_cost_search(
        every,
        "GATE",
        "LIB"
    )

    # Mengambil keputusan menggunakan ACCESS-PATH.
    ours = decide(initial_state(), graph)

    # Memastikan hasil UCS sama dengan biaya minimum brute force.
    assert (
        ours["cost"],
        ours["path"]
    ) == routes[0], "UCS tidak optimal"

    # Menampilkan perbandingan hasil.
    lines += [
        f"Baseline (abaikan tangga): "
        f"{'-'.join(base_path)} = {base_cost} -> TIDAK LEGAL",

        f"ACCESS-PATH: "
        f"{'-'.join(ours['path'])} = {ours['cost']} -> legal",

        f"Sama dengan minimum brute force: YA. "
        f"Selisih terhadap baseline: "
        f"+{ours['cost'] - base_cost}"
    ]

    # Menyimpan hasil evaluasi.
    save(
        "baseline_dan_metrik.txt",
        "\n".join(lines)
    )


# 5. SIMULASI GANGGUAN DAN PERENCANAAN ULANG


def fault_scenario(graph, title, moves, closures):
    """
    Mensimulasikan perubahan kondisi jalur.

    Contohnya:
    - Jalur ditutup sebelum pengguna masuk.
    - Jalur ditutup ketika pengguna sudah berada di node tertentu.
    - Semua akses menuju tujuan ditutup.

    Sistem akan memeriksa state aktual dan menentukan
    apakah rencana lama masih dapat digunakan atau
    harus dilakukan perencanaan ulang.

    Catatan presentasi:
    Ini menunjukkan bahwa ACCESS-PATH bersifat dinamis.
    Sistem tidak hanya menghasilkan rute di awal,
    tetapi juga merespons perubahan kondisi lingkungan.
    """

    # Membuat state awal pengguna.
    state = initial_state()

    # Menentukan rencana perjalanan awal.
    plan = decide(state, graph)

    out = [
        f"--- {title} ---",
        f"Rencana awal: {'-'.join(plan['path'])} "
        f"({plan['cost']})"
    ]

    # Menjalankan perpindahan pengguna sesuai skenario.
    for target in moves:

        state, feedback = move(
            state,
            graph,
            target
        )

        out.append(feedback["message"])

    out.append(f"STATE SEBELUM: {state}")

    # Menutup jalur sesuai skenario gangguan.
    for edge in closures:

        state, feedback = close_edge(
            state,
            graph,
            edge
        )

        out.append(
            f"EVENT: {feedback['message']}"
        )

    # Memantau apakah rencana awal masih dapat dilanjutkan.
    # Jika tidak, sistem akan mencoba menentukan rencana baru.
    plan, note = monitor_feedback(
        state,
        graph,
        plan
    )

    out.append(f"TINDAKAN: {note}")

    # Jika masih terdapat rute menuju tujuan,
    # sistem menjalankan rencana baru.
    if plan["status"] == "SUCCESS":

        out.append(
            f"RENCANA BARU: {'-'.join(plan['path'])} "
            f"(lanjutan {plan['cost']}, "
            f"total {plan['total_cost']})"
        )

        # Memindahkan pengguna mengikuti rute baru.
        for target in plan["path"][1:]:

            state, feedback = move(
                state,
                graph,
                target
            )

            out.append(feedback["message"])

    # Menampilkan state setelah seluruh proses.
    out.append(f"STATE SESUDAH: {state}")

    return "\n".join(out)



# 6. MENJALANKAN SELURUH SKENARIO GANGGUAN


def fault_injection(graph):
    """
    Menjalankan tiga skenario gangguan:

    1. B-D ditutup sebelum pengguna masuk ke B.
    2. B-D ditutup setelah pengguna berada di B.
    3. Seluruh akses menuju LIB ditutup.

    Tujuan:
    Menguji kemampuan sistem dalam menangani perubahan
    kondisi jalur dan menentukan tindakan yang sesuai.
    """

    save(
        "fault_injection.txt",
        "\n\n".join([
            fault_scenario(
                graph,
                "B-D ditutup sebelum masuk B",
                [],
                ["B-D"]
            ),

            fault_scenario(
                graph,
                "B-D ditutup setelah berada di B",
                ["B"],
                ["B-D"]
            ),

            fault_scenario(
                graph,
                "Semua akses ke LIB ditutup",
                [],
                ["C-LIB", "D-LIB"]
            )
        ])
    )



# 7. PENGUJIAN OTOMATIS

def run_tests():
    """
    Menjalankan seluruh pengujian sistem.

    Pengujian meliputi:
    - Membandingkan hasil aktual dengan hasil yang diharapkan.
    - Menentukan status PASS atau FAIL.
    - Menyimpan tabel pengujian.
    - Menjalankan unittest.

    PASS berarti hasil aktual sama dengan hasil yang diharapkan.
    FAIL berarti hasil aktual berbeda dari hasil yang diharapkan.
    """

    rows = []

    # Mengambil setiap kasus pengujian yang sudah didefinisikan.
    for case_id, category, given, expected, actual, reason in CASES:

        # Menjalankan fungsi pengujian.
        got = actual()

        # Menyimpan hasil perbandingan.
        rows.append([
            case_id,
            category,
            given,
            expected,
            got,
            "PASS" if got == expected else "FAIL",
            reason
        ])

    # Nama kolom tabel pengujian.
    header = [
        "ID",
        "Kategori",
        "Input",
        "Expected",
        "Actual",
        "Hasil",
        "Alasan"
    ]

    EVIDENCE.mkdir(exist_ok=True)

    # Menyimpan tabel pengujian ke format CSV.
    with open(
        EVIDENCE / "test_table.csv",
        "w",
        newline="",
        encoding="utf-8"
    ) as handle:

        csv.writer(handle).writerows(
            [header] + rows
        )

    # Membuat versi Markdown agar mudah dibaca.
    table = [
        header,
        ["---"] * len(header)
    ] + rows

    save(
        "test_table.md",
        "\n".join(
            "| " + " | ".join(row) + " |"
            for row in table
        )
    )

    # Menemukan seluruh unit test di dalam folder tests.
    suite = unittest.defaultTestLoader.discover(
        str(ROOT / "tests"),
        top_level_dir=str(ROOT)
    )

    # Menjalankan unit test dan menyimpan hasilnya.
    with open(
        EVIDENCE / "unittest_output.txt",
        "w",
        encoding="utf-8"
    ) as stream:

        stream.write(
            f"Python {platform.python_version()}\n"
        )

        result = unittest.TextTestRunner(
            stream=stream,
            verbosity=2
        ).run(suite)

    # Menampilkan hasil unit test.
    print(
        (EVIDENCE / "unittest_output.txt")
        .read_text(encoding="utf-8")
    )

    # Semua pengujian harus berhasil agar hasil akhir TRUE.
    return (
        result.wasSuccessful()
        and all(row[5] == "PASS" for row in rows)
    )


# 8. PROGRAM UTAMA


def main():
    """
    Mengatur cara program dijalankan.

    Terdapat dua mode:

    MODE 1 - Mode bukti:
    Program menjalankan seluruh pengujian otomatis
    menggunakan dataset K02 asli.

    MODE 2 - Mode input baru:
    Pengguna dapat menentukan posisi awal, tujuan,
    jalur yang ditutup, dan biaya yang sudah dikeluarkan.
    """

    parser = argparse.ArgumentParser(
        description="ACCESS-PATH P15 - rute tanpa tangga"
    )

    # Menentukan file dataset yang digunakan.
    parser.add_argument(
        "--data",
        default=str(CSV_PATH),
        help="CSV: from,to,cost,no_stairs"
    )

    # Menentukan posisi awal pengguna.
    parser.add_argument(
        "--start",
        help="posisi aktual, mis. GATE"
    )

    # Menentukan tujuan perjalanan.
    parser.add_argument(
        "--goal",
        default="LIB"
    )

    # Menentukan jalur yang sedang ditutup.
    # action append memungkinkan lebih dari satu jalur.
    parser.add_argument(
        "--close",
        action="append",
        default=[],
        help="mis. B-D (boleh berulang)"
    )

    # Menentukan biaya yang sudah dikeluarkan pengguna.
    parser.add_argument(
        "--cost-so-far",
        "--current-cost",
        type=float,
        default=0
    )

    args = parser.parse_args()

    # Memuat dan memvalidasi dataset.
    try:

        graph = load_graph(args.data)

    except DataError as error:

        print(f"DATA_ERROR: {error}")
        return 2


    # MODE INPUT BARU


    if args.start is not None:

        # Mengambil biaya perjalanan sebelumnya.
        cost = args.cost_so_far

        # Mengubah biaya menjadi integer jika tidak memiliki desimal.
        cost = int(cost) if cost.is_integer() else cost

        # Membentuk state berdasarkan input pengguna.
        decision = decide(
            {
                "position": args.start,
                "goal": args.goal,
                "closed_edges": args.close,
                "cost_so_far": cost
            },
            graph
        )

        # Menampilkan penjelasan hasil keputusan sistem.
        print(explain(decision))

        # SUCCESS menghasilkan kode keluar 0.
        # Selain SUCCESS menghasilkan kode keluar 1.
        return (
            0
            if decision["status"] == "SUCCESS"
            else 1
        )

    # MODE BUKTI OTOMATIS
   
    # Mode bukti hanya boleh menggunakan dataset K02 asli.
    if Path(args.data).resolve() != CSV_PATH:

        parser.error(
            "mode bukti hanya untuk CSV K02 asli; "
            "gunakan --start untuk data lain"
        )

    # 1. Menjalankan pencarian dan validasi awal.
    initial_run(graph)

    # 2. Membuktikan optimalitas rute dengan brute force.
    evaluate(graph)

    # 3. Menguji perubahan kondisi dan gangguan jalur.
    fault_injection(graph)

    # 4. Menjalankan seluruh pengujian otomatis.
    return 0 if run_tests() else 1


# 9. TITIK AWAL EKSEKUSI PROGRAM

if __name__ == "__main__":

    # Menjalankan program utama.
    # sys.exit digunakan agar kode status keberhasilan
    # atau kegagalan dapat dibaca oleh sistem operasi.
    sys.exit(main())
