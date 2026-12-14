
# ==========================================
# PROGRAM UTAMA SISTEM LAB-KIT
# ==========================================

import json
from pathlib import Path

from labkit.validation import validate_input
from labkit.planner import search_plan, replan
from labkit.explanation import explain_plan, explain_no_plan


# ==========================================
# DATA 11 SKENARIO PENGUJIAN
# ==========================================

TEST_CASES = {
    "1": {
        "name": "Semua fasilitas tersedia",
        "data": {
            "authorized": 1,
            "primary_display_ok": 1,
            "backup_display_ok": 1,
            "network_ok": 1,
            "kit_available": 1
        },
        "mode": "initial"
    },
    "2": {
        "name": "Layar utama rusak, layar cadangan tersedia",
        "data": {
            "authorized": 1,
            "primary_display_ok": 0,
            "backup_display_ok": 1,
            "network_ok": 1,
            "kit_available": 1
        },
        "mode": "initial"
    },
    "3": {
        "name": "Kedua layar tidak tersedia",
        "data": {
            "authorized": 1,
            "primary_display_ok": 0,
            "backup_display_ok": 0,
            "network_ok": 1,
            "kit_available": 1
        },
        "mode": "initial"
    },
    "4": {
        "name": "Tidak ada otorisasi",
        "data": {
            "authorized": 0,
            "primary_display_ok": 1,
            "backup_display_ok": 1,
            "network_ok": 1,
            "kit_available": 1
        },
        "mode": "initial"
    },
    "5": {
        "name": "Jaringan tidak tersedia",
        "data": {
            "authorized": 1,
            "primary_display_ok": 1,
            "backup_display_ok": 1,
            "network_ok": 0,
            "kit_available": 1
        },
        "mode": "initial"
    },
    "6": {
        "name": "Kit praktikum tidak tersedia",
        "data": {
            "authorized": 1,
            "primary_display_ok": 1,
            "backup_display_ok": 1,
            "network_ok": 1,
            "kit_available": 0
        },
        "mode": "initial"
    },
    "7": {
        "name": "Input tidak lengkap",
        "data": {
            "authorized": 1,
            "primary_display_ok": 1,
            "backup_display_ok": 1,
            "network_ok": 1
        },
        "mode": "initial"
    },
    "8": {
        "name": "Input tidak valid",
        "data": {
            "authorized": 2,
            "primary_display_ok": 1,
            "backup_display_ok": 1,
            "network_ok": 1,
            "kit_available": 1
        },
        "mode": "initial"
    },
    "9": {
        "name": "Replanning menggunakan layar cadangan",
        "data": {
            "authorized": 1,
            "primary_display_ok": 0,
            "backup_display_ok": 1,
            "network_ok": 1,
            "kit_available": 1
        },
        "mode": "replanning"
    },
    "10": {
        "name": "Replanning, kedua layar tidak tersedia",
        "data": {
            "authorized": 1,
            "primary_display_ok": 0,
            "backup_display_ok": 0,
            "network_ok": 1,
            "kit_available": 1
        },
        "mode": "replanning"
    },
    "11": {
        "name": "T5 - Konflik beberapa kendala sekaligus",
        "data": {
            "authorized": 0,
            "primary_display_ok": 0,
            "backup_display_ok": 0,
            "network_ok": 0,
            "kit_available": 0
        },
        "mode": "initial"
    }
}


# ==========================================
# MEMBACA DATASET JSON
# ==========================================

def load_dataset():

    file_path = Path(__file__).parent / "data" / "dataset.json"

    with open(file_path, "r", encoding="utf-8") as file:
        dataset = json.load(file)

    return dataset


# Mengambil data dari dataset.json
DATASET = load_dataset()

# Memperbarui data skenario 1-6 menggunakan dataset
for item in DATASET:

    number = item["case_id"].replace("L", "")

    if number in TEST_CASES and number in ["1", "2", "3", "4", "5", "6"]:

        TEST_CASES[number]["data"] = {
            key: value
            for key, value in item.items()
            if key != "case_id"
        }


# ==========================================
# INPUT MANUAL PENGGUNA
# ==========================================

def run_manual_test():

    print("\n================================")
    print("INPUT MANUAL KONDISI LAB-KIT")
    print("================================")

    print("Masukkan nilai 1 atau 0.")
    print("1 = tersedia / ya")
    print("0 = tidak tersedia / tidak")
    print("Tekan ENTER jika data belum diketahui.")

    fields = [
        "authorized",
        "primary_display_ok",
        "backup_display_ok",
        "network_ok",
        "kit_available"
    ]

    data = {}

    for field in fields:

        value = input(f"{field}: ").strip()

        if value == "":
            data[field] = None

        else:
            try:
                data[field] = int(value)

            except ValueError:
                data[field] = value

    print("\nData yang dimasukkan:")

    for key, value in data.items():
        print(f"{key}: {value}")

    # Validasi input
    valid, message = validate_input(data)

    print("\nValidasi:", message)

    if not valid:

        print("\nStatus: NOT READY")
        print("Pencarian rencana tidak dilakukan.")
        return

    # Perencanaan awal
    print("\nMode: PERENCANAAN AWAL")

    plan, total_cost = search_plan(data)

    if plan is not None:

        print("\nStatus: READY")
        print("\nUrutan aksi:")

        for i, action in enumerate(plan, start=1):
            print(f"{i}. {action}")

        print("\nTotal biaya:", total_cost)

        explain_plan(plan, data)

    else:

        print("\nStatus: NOT READY")
        print("Alasan:", explain_no_plan(data))
        print("Tidak ditemukan rencana.")


# ==========================================
# MENAMPILKAN MENU PENGUJIAN
# ==========================================

def show_menu():

    print("\nSISTEM PERENCANAAN LAB-KIT")
    print("==========================")
    print("PILIH SKENARIO PENGUJIAN")
    print("--------------------------")

    for number, test in TEST_CASES.items():
        print(f"{number}. {test['name']}")

    print("12. Input kondisi LAB-KIT secara manual")
    print("0. Keluar")
    print("--------------------------")


# ==========================================
# MENJALANKAN PENGUJIAN
# ==========================================

def run_test(number):

    test = TEST_CASES[number]
    data = test["data"]
    mode = test["mode"]

    print("\n================================")
    print("PENGUJIAN:", test["name"])
    print("================================")

    # Validasi input
    valid, message = validate_input(data)

    print("\nValidasi:", message)

    if not valid:

        print("\nStatus: NOT READY")
        print("Pencarian rencana tidak dilakukan.")
        return

    # ======================================
    # MODE PERENCANAAN AWAL
    # ======================================

    if mode == "initial":

        print("\nMode: PERENCANAAN AWAL")

        plan, total_cost = search_plan(data)

        if plan is not None:

            print("\nStatus: READY")
            print("\nUrutan aksi:")

            for i, action in enumerate(plan, start=1):
                print(f"{i}. {action}")

            print("\nTotal biaya:", total_cost)

            explain_plan(plan, data)

        else:

            print("\nStatus: NOT READY")
            print("Alasan:", explain_no_plan(data))
            print("Tidak ditemukan rencana.")

    # ======================================
    # MODE REPLANNING
    # ======================================

    else:

        print("\nMode: REPLANNING")

        executed_actions = [
            "OPEN_ROOM",
            "POWER_ON"
        ]

        print("\nAksi yang sudah dilakukan:")

        for i, action in enumerate(executed_actions, start=1):
            print(f"{i}. {action}")

        print("\nGangguan: Layar utama tidak tersedia.")

        new_plan, total_cost, executed_cost = replan(
            data,
            executed_actions
        )

        if new_plan is not None:

            print("\nStatus: REPLANNING")
            print("\nRencana baru:")

            for i, action in enumerate(new_plan, start=1):
                print(f"{i}. {action}")

            print("\nBiaya aksi sebelumnya:", executed_cost)
            print("Total biaya keseluruhan:", total_cost)
            print("Status akhir: READY")

            explain_plan(new_plan, data)

        else:

            print("\nStatus: NOT READY")
            print("Alasan:", explain_no_plan(data))
            print("Tidak ditemukan rencana baru.")
            print("Biaya aksi sebelumnya:", executed_cost)
            print("Aksi lanjutan tidak dijalankan.")


# ==========================================
# PROGRAM UTAMA
# ==========================================

def main():

    while True:

        show_menu()

        choice = input("Pilih pengujian (0-12): ").strip()

        if choice == "0":

            print("\nProgram selesai. Terima kasih!")
            break

        elif choice == "12":

            run_manual_test()

        elif choice in TEST_CASES:

            run_test(choice)

        else:

            print("\nPilihan tidak valid. Silakan pilih 0-12.")


# ==========================================
# MENJALANKAN PROGRAM
# ==========================================

if __name__ == "__main__":
    main()
