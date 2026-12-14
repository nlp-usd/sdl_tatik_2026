"""Validasi dataset CSV, state, dan penutupan jalur. Data salah tidak pernah 'diperbaiki' diam-diam."""
import csv
import math
import re

COLUMNS = ["from", "to", "cost", "no_stairs"]
UNKNOWN_TOKENS = {"", "unknown", "none", "null", "na", "?"}
NODE_PATTERN = re.compile(r"^[A-Z][A-Z0-9_]*$")


class DataError(ValueError):
    """Kesalahan struktur dataset: seluruh pencarian harus dihentikan."""


def edge_key(a, b):
    return tuple(sorted((a, b)))


def read_rows(csv_path):
    """Membaca CSV asli apa adanya (utf-8-sig menangani BOM)."""
    try:
        with open(csv_path, newline="", encoding="utf-8-sig") as handle:
            reader = csv.DictReader(handle)
            if reader.fieldnames != COLUMNS:
                raise DataError(f"Header harus persis {COLUMNS}, terbaca {reader.fieldnames}")
            return list(reader)
    except OSError as error:
        raise DataError(f"CSV tidak dapat dibaca: {error}") from error
    except UnicodeDecodeError as error:
        raise DataError("CSV bukan teks UTF-8") from error


def _parse_cost(text):
    """Biaya valid: angka hingga dan > 0. Selain itu None."""
    try:
        value = float(text.strip())
    except (AttributeError, ValueError):
        return None
    if not math.isfinite(value) or value <= 0:
        return None
    return int(value) if value.is_integer() else value


def build_graph(rows):
    """Mengubah baris CSV menjadi graf tidak berarah beserta status tiap record."""
    if not rows:
        raise DataError("Dataset kosong")
    edges, records = {}, []
    for number, row in enumerate(rows, start=2):
        if None in row or any(row.get(column) is None for column in COLUMNS):
            raise DataError(f"Baris {number}: jumlah kolom tidak sesuai")
        a, b = row["from"].strip(), row["to"].strip()
        if not (NODE_PATTERN.match(a) and NODE_PATTERN.match(b)):
            raise DataError(f"Baris {number}: kode simpul tidak valid ({a!r}, {b!r})")
        if a == b:
            raise DataError(f"Baris {number}: edge ke simpul sendiri ({a})")
        key = edge_key(a, b)
        if key in edges:
            raise DataError(f"Baris {number}: edge {a}-{b} muncul lebih dari sekali")

        cost = _parse_cost(row["cost"])
        flag = row["no_stairs"].strip().lower()
        no_stairs = {"1": True, "0": False}.get(flag)
        if cost is None:
            status, note = "INVALID", f"cost tidak valid: {row['cost']!r}"
        elif flag in UNKNOWN_TOKENS:
            status, note = "UNKNOWN", "atribut no_stairs belum diketahui"
        elif no_stairs is None:
            status, note = "INVALID", f"no_stairs harus 0 atau 1: {row['no_stairs']!r}"
        else:
            status, note = "VALID", "tanpa tangga" if no_stairs else "bertangga"

        edges[key] = {"cost": cost, "no_stairs": no_stairs, "status": status, "note": note}
        records.append({"row": number, "from": a, "to": b, "cost": row["cost"],
                        "no_stairs": row["no_stairs"], "status": status, "note": note})
    nodes = {node for key in edges for node in key}
    return {"nodes": nodes, "edges": edges, "records": records}


def load_graph(csv_path):
    return build_graph(read_rows(csv_path))


def parse_edge(item, graph):
    """Menerima 'B-D' atau ('B','D'). Edge yang tidak ada di dataset ditolak."""
    parts = item.split("-") if isinstance(item, str) else item
    if (not isinstance(parts, (list, tuple)) or len(parts) != 2
            or not all(isinstance(part, str) for part in parts)):
        raise ValueError(f"Format penutupan salah: {item!r} (gunakan contoh B-D)")
    key = edge_key(*parts)
    if key not in graph["edges"]:
        raise ValueError(f"Edge yang ditutup tidak ada di dataset: {item!r}")
    return key


def _is_cost(value):
    return (isinstance(value, (int, float)) and not isinstance(value, bool)
            and math.isfinite(value) and value >= 0)


def validate_state(state, graph):
    """Mengembalikan (state_bersih, daftar_error)."""
    errors = []
    for field in ("position", "goal"):
        value = state.get(field)
        if not isinstance(value, str) or value not in graph["nodes"]:
            errors.append(f"{field} tidak dikenal: {value!r}")

    closed = set()
    items = state.get("closed_edges", [])
    if not isinstance(items, (list, tuple, set)):
        errors.append("closed_edges harus berupa daftar")
        items = []
    for item in items:
        try:
            closed.add(parse_edge(item, graph))
        except ValueError as error:
            errors.append(str(error))

    cost = state.get("cost_so_far", 0)
    if not _is_cost(cost):
        errors.append(f"cost_so_far harus angka >= 0: {cost!r}")

    path = state.get("path_so_far", [])
    if path and not errors:
        if not all(isinstance(node, str) for node in path) or path[-1] != state["position"]:
            errors.append("path_so_far harus berakhir di posisi aktual")
        else:
            steps = [graph["edges"].get(edge_key(a, b)) for a, b in zip(path, path[1:])]
            if any(step is None or step["cost"] is None for step in steps):
                errors.append("path_so_far memuat edge yang tidak ada/tidak valid")
            elif not math.isclose(sum(step["cost"] for step in steps), cost):
                errors.append("cost_so_far tidak sama dengan biaya path_so_far")

    clean = {"position": state.get("position"), "goal": state.get("goal"),
             "closed_edges": sorted(closed), "cost_so_far": cost, "path_so_far": list(path)}
    return clean, errors
