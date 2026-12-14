"""Baseline sederhana (pembanding evaluasi): daftar periksa berurutan TANPA validasi dan
TANPA langkah keselamatan. Mewakili 'cek daya -> kabel -> ping -> login' biasa."""
# ==================== RINGKASAN FILE ====================
# baseline.py berisi sistem PEMBANDING (baseline) yang sengaja sederhana: hanya daftar periksa
# berurutan 'daya -> kabel -> ping -> login'. Tujuannya sebagai tolok ukur: dibandingkan dengan
# engine utama untuk menunjukkan bahwa validasi dan langkah keselamatan memang memberi nilai tambah.
#
# Kelemahan yang disengaja pada baseline ini:
#   - tidak memeriksa suhu dan status sensor sama sekali
#   - tidak memvalidasi data (nilai kosong/salah tipe lolos diam-diam)
from __future__ import annotations

# Hanya untuk petunjuk tipe (type hint).
from typing import Any, Dict


# Menerima satu data perangkat (dictionary) dan mengembalikan nama aksi (string).
# r.get(nama) mengembalikan None jika field tidak ada, sehingga tidak error.
def baseline_decision(r: Dict[str, Any]) -> str:
    # Cek 1: lampu daya mati -> CHECK_POWER.
    # Catatan: None == 0 bernilai False, jadi data kosong dianggap 'tidak mati' dan lolos begitu saja (tanpa validasi).
    if r.get("power_led") == 0:
        return "CHECK_POWER"
    # Cek 2: lampu link mati -> CHECK_CABLE.
    if r.get("link_led") == 0:
        return "CHECK_CABLE"
    # Cek 3: ping gagal -> DIAG_NETWORK.
    if r.get("ping_ok") == 0:
        return "DIAG_NETWORK"
    # Cek 4: autentikasi gagal -> GUIDE_OFFICIAL_LOGIN.
    if r.get("auth_ok") == 0:
        return "GUIDE_OFFICIAL_LOGIN"
    # Semua cek lolos -> READY. Kelemahan: tetap READY walaupun suhu 90 derajat, sensor rusak, atau data kosong.
    return "READY"
