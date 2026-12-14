
# ==========================================
# MODEL AKSI SISTEM LAB-KIT (STRIPS)
# ==========================================

from dataclasses import dataclass


# Menyimpan informasi setiap aksi
@dataclass
class Action:
    name: str
    pre_facts: dict
    pre_state: set
    add_effect: set
    delete_effect: set
    cost: int


# Daftar semua aksi yang dapat dilakukan agen
ACTIONS = [
    Action(
        "OPEN_ROOM",
        {"authorized": 1},
        {"room_closed"},
        {"room_open"},
        {"room_closed"},
        1
    ),

    Action(
        "POWER_ON",
        {},
        {"room_open", "power_off"},
        {"power_on"},
        {"power_off"},
        1
    ),

    Action(
        "NET_ON",
        {"network_ok": 1},
        {"power_on", "net_off"},
        {"net_on"},
        {"net_off"},
        1
    ),

    Action(
        "CONNECT_PRIMARY",
        {"primary_display_ok": 1},
        {"power_on", "display_none"},
        {"display_connected"},
        {"display_none"},
        1
    ),

    Action(
        "CONNECT_BACKUP",
        {"backup_display_ok": 1},
        {"power_on", "display_none"},
        {"display_connected"},
        {"display_none"},
        2
    ),

    Action(
        "PREPARE_KIT",
        {"kit_available": 1},
        {"room_open", "kit_pending"},
        {"kit_ready"},
        {"kit_pending"},
        1
    ),

    Action(
        "DECLARE_READY",
        {},
        {
            "power_on",
            "net_on",
            "display_connected",
            "kit_ready",
            "not_ready"
        },
        {"ready"},
        {"not_ready"},
        1
    )
]
