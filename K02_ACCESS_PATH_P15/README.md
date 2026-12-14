# K02 ACCESS-PATH (P15)

Rekomendasi rute tanpa tangga GATE ke LIB dengan Uniform-Cost Search (UCS).
Anggota: Yohanes Pathema (255314092), Natalia Margareta (255314093),
Elisabeth Laura Angelina (255314115).

## Kebutuhan
Python 3.8+ (diuji pada 3.13.9). Hanya pustaka standar, offline, tanpa seed (deterministik).

## Menjalankan (dari folder ini, pada terminal baru)
    python main.py                               # semua trace, evaluasi, gangguan, dan tes
    python -m unittest discover -s tests -t .    # tes saja
    python main.py --start GATE --close B-D      # input baru
    python main.py --start B --close B-D --cost-so-far 3
    python main.py --data peta_lain.csv --start GATE --goal LIB

Di Linux/macOS gunakan `python3`. Exit code: 0 sukses, 1 tanpa rute/input salah, 2 data salah.
`python main.py` menulis ulang berkas bukti di `evidence/`.

## Data dan sumber
`data/K02_ACCESS_PATH.csv`: peta **sintetis** dari kartu kasus K02, kolom `from,to,cost,no_stairs`,
8 edge tidak berarah. Desain dan expected result: laporan P14 kelompok.

## Input dan output
- Input: posisi, tujuan, daftar edge ditutup, biaya terpakai.
- Output: status (`SUCCESS`, `NO_ROUTE`, `INVALID_INPUT`, `DATA_ERROR`), rute, biaya, trace R0-R7.

## Struktur
- `src/validation.py`: baca CSV dan validasi
- `src/search.py`: filter constraint, UCS, fungsi inti `decide(state, graph)`
- `src/explanation.py`: explanation trace
- `src/state.py`: `close_edge`, `move`, `monitor_feedback` (simulasi)
- `tests/`: kasus T01-T13 dan unit test
- `evidence/`: validasi record, trace, baseline, gangguan, tabel tes, sebelum/sesudah

## Hasil dataset awal (cocok dengan expected P14)
GATE -> B -> D -> LIB, biaya 3+2+3 = 8. A-C dan B-C ditolak karena `no_stairs=0`.
