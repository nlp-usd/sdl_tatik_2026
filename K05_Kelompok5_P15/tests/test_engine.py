"""Unit test (assert sungguhan), satu test per kasus.
Jalankan:  python -m unittest discover -s tests -v"""
# ==================== RINGKASAN FILE ====================
# test_engine.py = UNIT TEST dengan assert sungguhan memakai pustaka standar unittest.
# File ini TIDAK menulis satu fungsi tes per kasus secara manual. Sebagai gantinya, untuk setiap
# hasil dari run_all() (di cases.py) dibuat sebuah method tes secara OTOMATIS dan ditambahkan
# ke class TestDeviceHelp. Hasilnya: satu tes unittest per kasus (T1 s.d. T39).
# Jalankan:  python -m unittest discover -s tests -v
import os
# re: untuk membersihkan nama kategori menjadi nama method yang aman.
import re
# sys: jalur impor.
import sys
# unittest: kerangka unit test bawaan Python.
import unittest

# Tambahkan folder tests agar `from cases import ...` berhasil.
sys.path.insert(0, os.path.dirname(__file__))
# run_all() menjalankan semua kasus dan mengembalikan daftar Result.
from cases import run_all  # noqa: E402


# Class tes. Awalnya kosong (pass); method tes akan ditambahkan otomatis oleh _add() di bawah.
class TestDeviceHelp(unittest.TestCase):
    pass


# Membuat satu method tes dari satu Result lalu memasangnya ke class TestDeviceHelp.
def _add(result):
    # Method tes yang dibuat: assert bahwa hasil aktual sama dengan expected.
    def test(self):
        # Jika berbeda, tes GAGAL dan pesan menyebut ID, kategori, dan input agar mudah dilacak.
        self.assertEqual(result.actual, result.expected,
                         f"{result.test_id} [{result.category}]: {result.input_text}")
    # Ubah kategori menjadi bentuk aman untuk nama method (huruf kecil, selain huruf/angka jadi garis bawah).
    slug = re.sub(r"[^a-z0-9]+", "_", result.category.lower()).strip("_")
    # Docstring tes = 'ID: input' (muncul pada output unittest -v).
    test.__doc__ = f"{result.test_id}: {result.input_text}"
    # Pasang method ke class dengan nama seperti test_06_boundary. setattr menambahkan atribut secara dinamis.
    setattr(TestDeviceHelp, f"test_{int(result.test_id[1:]):02d}_{slug}", test)


# Untuk setiap hasil tes...
for _r in run_all():
    # ...buat dan pasang method tesnya.
    _add(_r)

# Jika file dijalankan langsung, jalankan unittest.
if __name__ == "__main__":
    unittest.main()
