"""Explanation trace yang menunjuk aturan R0-R7."""

RULES = {
    "R0": "Input harus valid sebelum pencarian",
    "R1": "Edge yang ditutup tidak boleh digunakan",
    "R2": "Mode tanpa tangga menolak no_stairs=0",
    "R3": "Pilih rute legal dengan total biaya minimum (UCS)",
    "R4": "Replanning dari posisi aktual; biaya lama tetap dihitung",
    "R5": "Biaya sama: urutan simpul alfabetis",
    "R6": "Tanpa rute legal: nyatakan gagal, jangan beri rute ilegal",
    "R7": "Atribut unknown/invalid tidak dianggap aman; verifikasi manusia",
}


def _route(path):
    return " -> ".join(path)


def explain(decision):
    state = decision["state"]
    lines = [f"Posisi={state['position']} | Tujuan={state['goal']} | "
             f"Biaya terpakai={state['cost_so_far']}",
             f"Status: {decision['status']}"]
    if decision["status"] == "INVALID_INPUT":
        lines += [f"[R0] {error}" for error in decision["errors"]]
        lines.append("Pencarian tidak dijalankan. Perbaiki input lalu ulangi.")
        return "\n".join(lines)

    lines += [f"[{rule}] {a}-{b}: {reason}" for (a, b), rule, reason in decision["rejected"]]
    for number, step in enumerate(decision["log"], start=1):
        pushed = ", ".join(f"{node}={cost}" for node, cost in step["pushed"]) or "-"
        lines.append(f"  UCS {number}: proses {step['node']} g={step['cost']} "
                     f"via {_route(step['path'])}; antrean + {pushed}")

    if decision["status"] == "SUCCESS":
        lines.append(f"[R3/R5] Rute {_route(decision['path'])}, biaya lanjutan {decision['cost']}")
        if state["cost_so_far"]:
            lines.append(f"[R4] Total = {state['cost_so_far']} + {decision['cost']} "
                         f"= {decision['total_cost']}")
    else:
        lines.append(f"[R6] {RULES['R6']}. Hubungi petugas.")
    if decision["unverified"]:
        lines.append("[R7] PERINGATAN: data belum lengkap/valid; hasil hanya berlaku "
                     "untuk edge terverifikasi.")
    lines.append("Catatan: rekomendasi pada peta sintetis, bukan bukti aksesibilitas fisik.")
    return "\n".join(lines)
