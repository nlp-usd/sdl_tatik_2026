"""Keputusan inti: filter constraint + Uniform-Cost Search (UCS)."""
import heapq

from .validation import validate_state


def filter_edges(graph, closed, require_no_stairs=True):
    """Aturan R1 (ditutup), R7 (unknown/invalid), R2 (tangga)."""
    adjacency = {node: [] for node in graph["nodes"]}
    rejected, unverified = [], []
    for key, edge in graph["edges"].items():
        a, b = key
        if key in closed:
            rejected.append((key, "R1", "ditutup"))
        elif edge["cost"] is None or (require_no_stairs and edge["status"] != "VALID"):
            rejected.append((key, "R7", edge["note"]))
            unverified.append(key)
        elif require_no_stairs and not edge["no_stairs"]:
            rejected.append((key, "R2", "bertangga (no_stairs=0)"))
        else:
            adjacency[a].append((b, edge["cost"]))
            adjacency[b].append((a, edge["cost"]))
    return adjacency, rejected, unverified


def uniform_cost_search(adjacency, start, goal):
    """Prioritas (biaya, jalur): biaya terkecil, lalu urutan simpul alfabetis."""
    queue = [(0, (start,))]
    visited, log = set(), []
    while queue:
        cost, path = heapq.heappop(queue)
        node = path[-1]
        if node in visited:
            continue
        visited.add(node)
        step = {"node": node, "cost": cost, "path": list(path), "pushed": []}
        log.append(step)
        if node == goal:
            return list(path), cost, log
        for neighbor, weight in sorted(adjacency[node]):
            if neighbor not in visited:
                heapq.heappush(queue, (cost + weight, path + (neighbor,)))
                step["pushed"].append((neighbor, cost + weight))
    return None, None, log


def decide(state, graph):
    """Fungsi inti: state -> keputusan. Tidak bergantung pada ID test/sampel."""
    clean, errors = validate_state(state, graph)
    result = {"status": "INVALID_INPUT", "path": [], "cost": None, "total_cost": None,
              "errors": errors, "state": clean, "rejected": [], "unverified": [],
              "log": [], "needs_human": True}
    if errors:
        return result

    adjacency, rejected, unverified = filter_edges(graph, set(clean["closed_edges"]))
    path, cost, log = uniform_cost_search(adjacency, clean["position"], clean["goal"])
    result.update(rejected=rejected, unverified=unverified, log=log)
    if path is None:
        result["status"] = "NO_ROUTE"
    else:
        result.update(status="SUCCESS", path=path, cost=cost,
                      total_cost=clean["cost_so_far"] + cost,
                      needs_human=bool(unverified))
    return result
