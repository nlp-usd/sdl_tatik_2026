
# ==========================================
# ALGORITMA UNIFORM COST SEARCH (UCS)
# ==========================================

import heapq

from labkit.actions import ACTIONS


# Kondisi awal laboratorium
INITIAL_STATE = frozenset({
    "room_closed",
    "power_off",
    "net_off",
    "display_none",
    "kit_pending",
    "not_ready"
})


# Kondisi yang harus dipenuhi agar laboratorium siap
GOAL_STATE = {
    "power_on",
    "net_on",
    "display_connected",
    "kit_ready",
    "ready"
}


def is_goal(state):
    """Memeriksa apakah kondisi laboratorium sudah siap."""
    return GOAL_STATE.issubset(state)


def can_apply(action, state, data):
    """Memeriksa apakah suatu aksi boleh dijalankan."""

    for field, value in action.pre_facts.items():
        if data.get(field) != value:
            return False

    if not action.pre_state.issubset(state):
        return False

    return True


def apply_action(action, state):
    """Menghasilkan kondisi baru setelah aksi dilakukan."""

    new_state = set(state)
    new_state.difference_update(action.delete_effect)
    new_state.update(action.add_effect)

    return frozenset(new_state)


def search_plan(data, start_state=None):
    """Mencari rencana dengan total biaya paling rendah."""

    # Gunakan kondisi awal khusus jika tersedia
    if start_state is None:
        start_state = INITIAL_STATE

    # Antrian prioritas
    queue = []
    counter = 0

    heapq.heappush(
        queue,
        (0, counter, start_state, [])
    )

    # Menyimpan biaya terbaik setiap kondisi
    best_cost = {start_state: 0}

    while queue:

        cost, _, state, plan = heapq.heappop(queue)

        if cost > best_cost.get(state, float("inf")):
            continue

        if is_goal(state):
            return plan, cost

        for action in ACTIONS:

            if can_apply(action, state, data):

                new_state = apply_action(action, state)
                new_cost = cost + action.cost

                if new_cost < best_cost.get(
                    new_state, float("inf")
                ):
                    best_cost[new_state] = new_cost
                    counter += 1

                    new_plan = plan + [action.name]

                    heapq.heappush(
                        queue,
                        (
                            new_cost,
                            counter,
                            new_state,
                            new_plan
                        )
                    )

    return None, None

def replan(data, executed_actions):
    """Membuat rencana baru berdasarkan aksi yang sudah dilakukan."""

    # Mulai dari kondisi awal laboratorium
    state = INITIAL_STATE
    executed_cost = 0

    # Terapkan aksi yang sudah selesai
    for action_name in executed_actions:

        # Cari aksi berdasarkan namanya
        action = next(
            (a for a in ACTIONS if a.name == action_name),
            None
        )

        # Periksa apakah aksi valid
        if action is None or not can_apply(action, state, data):
            return None, None, None

        # Perbarui kondisi laboratorium
        state = apply_action(action, state)

        # Tambahkan biaya aksi yang sudah dilakukan
        executed_cost += action.cost

    # Cari rencana baru dari kondisi terakhir
    new_plan, remaining_cost = search_plan(
        data,
        start_state=state
    )

    # Jika tidak ada rencana baru
    if new_plan is None:
        return None, None, executed_cost

    # Hitung biaya keseluruhan
    total_cost = executed_cost + remaining_cost

    return new_plan, total_cost, executed_cost
