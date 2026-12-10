import random

import pytest

from btree import BTree


def brute_force_rentang(daftar, lo, hi):
    hasil = []
    for key, value in sorted(daftar):
        if lo <= key <= hi:
            hasil.append((key, value))
    return hasil


@pytest.mark.parametrize("order", [3, 16, 128])
def test_insert_dan_range_search_sama_dengan_brute_force(order):
    btree = BTree(order)
    random.seed(42)
    data = []
    for i in range(300):
        key = (random.randint(0, 500), i)
        value = "file%d" % i
        data.append((key, value))
        btree.insert(key, value)

    assert btree.count == 300
    assert len(btree.entries()) == 300

    for lo, hi in [(0, 100), (100, 300), (499, 500), (600, 700)]:
        hasil = btree.range_search((lo, -1), (hi, 2 ** 40))
        assert hasil == brute_force_rentang(data, (lo, -1), (hi, 2 ** 40))

    # batas inklusif: key dengan size sama dengan lo dan hi harus ikut
    hasil = btree.range_search((100, -1), (100, 2 ** 40))
    assert len(hasil) == len(brute_force_rentang(data, (100, -1), (100, 2 ** 40)))


@pytest.mark.parametrize("order", [3, 16, 128])
def test_lazy_delete_tidak_mengubah_struktur(order):
    btree = BTree(order)
    for i in range(200):
        btree.insert((i, i), "path%d" % i)

    tinggi_awal = btree.height()
    for i in range(0, 200, 2):
        assert btree.delete((i, i)) is True

    assert btree.count == 100
    assert btree.height() == tinggi_awal  # lazy delete tidak menghapus node
    assert btree.search((0, 0)) is None
    assert btree.search((1, 1)) == "path1"
    assert btree.delete((0, 0)) is False  # sudah dihapus

    hasil = btree.range_search((0, -1), (199, 2 ** 40))
    assert len(hasil) == 100
    for key, value in hasil:
        assert key[0] % 2 == 1


def test_order_lebih_besar_membuat_tree_lebih_pendek():
    kecil = BTree(3)
    besar = BTree(128)
    for i in range(10000):
        kecil.insert((i, i), "p%d" % i)
        besar.insert((i, i), "p%d" % i)

    assert kecil.height() > besar.height()

    kecil.search((9999, 9999))
    besar.search((9999, 9999))
    assert besar.last_visited <= kecil.last_visited


def test_key_duplikat_ditolak():
    btree = BTree(3)
    assert btree.insert((10, 1), "/a") is True
    assert btree.insert((10, 1), "/b") is False  # key sama tidak boleh masuk dua kali
    assert btree.count == 1
    assert btree.search((10, 1)) == "/a"
    assert btree.entries() == [((10, 1), "/a")]


def test_order_minimal_ditolak():
    with pytest.raises(ValueError):
        BTree(2)


def test_search_key_tidak_ada():
    btree = BTree(3)
    btree.insert((10, 1), "/a")
    assert btree.search((10, 2)) is None
    assert btree.search((11, 1)) is None
    btree.range_search((0, -1), (100, 2 ** 40))
    assert btree.last_visited >= 1
