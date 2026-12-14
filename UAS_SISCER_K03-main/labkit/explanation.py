
# ==========================================
# PENJELASAN AKSI SISTEM LAB-KIT
# ==========================================

from labkit.actions import ACTIONS


def get_action_reason(action_name, data):
    """Menjelaskan alasan suatu aksi dipilih."""

    reasons = {
        "OPEN_ROOM":
            "Pengguna memiliki otorisasi untuk membuka ruangan.",

        "POWER_ON":
            "Ruangan sudah dibuka sehingga listrik dapat dinyalakan.",

        "NET_ON":
            "Listrik sudah menyala dan jaringan tersedia.",

        "CONNECT_PRIMARY":
            "Layar utama tersedia dan dapat digunakan.",

        "CONNECT_BACKUP":
            "Layar utama tidak tersedia sehingga sistem menggunakan layar cadangan.",

        "PREPARE_KIT":
            "Ruangan sudah dibuka dan kit praktikum tersedia.",

        "DECLARE_READY":
            "Seluruh persyaratan laboratorium sudah terpenuhi."
    }

    return reasons.get(action_name, "Alasan aksi tidak diketahui.")

def explain_plan(plan, data):
    """Menampilkan alasan, perubahan state, dan biaya setiap aksi."""

    # Menghubungkan nama aksi dengan objek Action
    action_lookup = {
        action.name: action for action in ACTIONS
    }

    print("\nPENJELASAN RENCANA")
    print("==================")

    for i, action_name in enumerate(plan, start=1):

        action = action_lookup[action_name]

        print(f"\n{i}. {action_name}")

        # Menampilkan alasan aksi dipilih
        print("Alasan:", get_action_reason(action_name, data))

        # Menampilkan perubahan kondisi
        print("State ditambahkan:", sorted(action.add_effect))
        print("State dihapus:", sorted(action.delete_effect))

        # Menampilkan biaya aksi
        print("Biaya:", action.cost)



def explain_no_plan(data):
    """Menjelaskan seluruh penyebab kegagalan perencanaan."""

    reasons = []

    # Memeriksa otorisasi
    if data.get("authorized") != 1:
        reasons.append(
            "UNAUTHORIZED: Pengguna tidak memiliki otorisasi."
        )

    # Memeriksa ketersediaan display
    if (
        data.get("primary_display_ok") != 1
        and data.get("backup_display_ok") != 1
    ):
        reasons.append(
            "DISPLAY_UNAVAILABLE: "
            "Layar utama dan cadangan tidak tersedia."
        )

    # Memeriksa jaringan
    if data.get("network_ok") != 1:
        reasons.append(
            "NETWORK_UNAVAILABLE: Jaringan tidak tersedia."
        )

    # Memeriksa kit praktikum
    if data.get("kit_available") != 1:
        reasons.append(
            "KIT_UNAVAILABLE: Kit praktikum tidak tersedia."
        )

    # Mengembalikan seluruh penyebab
    if reasons:
        return "\n".join(reasons)

    return (
        "NO_PLAN: Tidak ditemukan rencana "
        "yang memenuhi seluruh persyaratan."
    )
