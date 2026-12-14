"""Acting (simulasi): perbarui state, terima event, dan pantau feedback."""
from .search import decide, filter_edges
from .validation import edge_key, parse_edge


def initial_state(start="GATE", goal="LIB"):
    return {"position": start, "goal": goal, "closed_edges": [],
            "cost_so_far": 0, "path_so_far": [start]}


def close_edge(state, graph, edge):
    """Event penutupan. Laporan tidak valid: state tetap, eskalasi ke manusia."""
    try:
        key = parse_edge(edge, graph)
    except ValueError as error:
        return state, {"ok": False, "message": f"ESKALASI: {error}"}
    closed = sorted(set(map(tuple, state["closed_edges"])) | {key})
    return {**state, "closed_edges": closed}, {"ok": True, "message": f"{key[0]}-{key[1]} ditutup"}


def move(state, graph, target):
    """Simulasi satu langkah. Langkah ilegal ditolak dan state tidak berubah."""
    position = state["position"]
    adjacency, _, _ = filter_edges(graph, set(map(tuple, state["closed_edges"])))
    if target not in dict(adjacency.get(position, [])):
        return state, {"ok": False, "message": f"Langkah {position}-{target} ditolak"}
    cost = graph["edges"][edge_key(position, target)]["cost"]
    new_state = {**state, "position": target,
                 "cost_so_far": state["cost_so_far"] + cost,
                 "path_so_far": state["path_so_far"] + [target]}
    return new_state, {"ok": True, "message": f"SIMULASI: sampai di {target} (+{cost})"}


def monitor_feedback(state, graph, plan):
    """Periksa apakah rencana masih legal pada state terbaru; jika tidak, replan."""
    adjacency, _, _ = filter_edges(graph, set(map(tuple, state["closed_edges"])))
    route = plan.get("path", [])
    remaining = route[route.index(state["position"]):] if state["position"] in route else []
    legal = bool(remaining) and all(b in dict(adjacency[a]) for a, b in zip(remaining, remaining[1:]))
    if legal and remaining[-1] == state["goal"]:
        return plan, "Rencana masih legal"
    new_plan = decide(state, graph)
    if new_plan["status"] == "SUCCESS":
        return new_plan, "Rencana lama batal, REPLAN dari posisi aktual"
    return new_plan, "BERHENTI: tidak ada rute legal, eskalasi ke petugas"
