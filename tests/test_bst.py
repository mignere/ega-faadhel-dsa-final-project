import pytest
from bst import BST

def test_insert_inorder_dan_height():
    bst = BST()
    for nama in ["mango", "apple", "zebra", "banana", "cherry"]:
        assert bst.insert(nama, f"Objek {nama}") is True

    # Duplikat harus ditolak (return False)
    assert bst.insert("apple", "Duplikat") is False

    # Urutan inorder harus alfabetis persis seperti trace kertas
    assert bst.inorder() == ["apple", "banana", "cherry", "mango", "zebra"]

    # Jalur terpanjang: mango -> apple -> banana -> cherry = 4 level
    assert bst.height() == 4


def test_search():
    bst = BST()
    bst.insert("mango", "Node Mango")
    bst.insert("apple", "Node Apple")

    assert bst.search("apple") == "Node Apple"
    assert bst.search("tidak_ada") is None


def test_delete_tiga_kasus():
    # Tree contoh mentor: kiwi (root), fig (kiri), pear (kanan), date (kiri fig), lime (kiri pear)
    bst = BST()
    for nama in ["kiwi", "fig", "pear", "date", "lime"]:
        bst.insert(nama, f"Node {nama}")

    # Kasus 1: Hapus leaf (0 anak) -> 'date'
    assert bst.delete("date") is True
    assert bst.inorder() == ["fig", "kiwi", "lime", "pear"]

    # Kasus 2: Hapus node dengan 1 anak -> 'pear' (hanya punya anak kiri 'lime')
    assert bst.delete("pear") is True
    assert bst.inorder() == ["fig", "kiwi", "lime"]

    # Kasus 3: Hapus node dengan 2 anak -> 'kiwi' (punya kiri 'fig' dan kanan 'lime')
    assert bst.delete("kiwi") is True
    assert bst.inorder() == ["fig", "lime"]
    assert bst.search("kiwi") is None


def test_delete_dua_anak_successor_bukan_anak_kanan():
    # Regresi bug: typo succesor_parent vs successor_parent membuat subtree hilang
    # saat successor bukan anak kanan langsung dari node yang dihapus.
    bst = BST()
    for nama in ["m", "c", "t", "p", "z", "o", "q"]:
        bst.insert(nama, nama)

    assert bst.delete("m") is True
    assert bst.inorder() == ["c", "o", "p", "q", "t", "z"]


def test_height_1000_nama_terurut_tanpa_recursion_error():
    # Regresi bug: height() rekursif gagal di tree degenerasi.
    bst = BST()
    nama_terurut = [f"file{i:04d}" for i in range(1, 1001)]
    for nama in nama_terurut:
        bst.insert(nama, nama)

    assert bst.height() == 1000
    assert bst.search(nama_terurut[-1]) == nama_terurut[-1]
    assert bst.last_visited == 1000


def test_search_menghitung_node_dikunjungi():
    bst = BST()
    for nama in ["m", "c", "t"]:
        bst.insert(nama, nama)

    bst.search("c")
    assert bst.last_visited == 2 # m lalu c

    bst.search("z")
    assert bst.last_visited == 2 # m lalu t, anak kanan t kosong


def test_delete_key_tidak_ada_dan_tree_satu_node():
    bst = BST()
    bst.insert("m", "Node m")

    assert bst.delete("tidak_ada") is False
    assert bst.inorder() == ["m"]

    # Menghapus satu-satunya node: root kembali kosong.
    assert bst.delete("m") is True
    assert bst.inorder() == []
    assert bst.height() == 0


def test_delete_node_hanya_anak_kanan():
    bst = BST()
    for nama in ["m", "c", "t", "z"]:
        bst.insert(nama, nama)

    # 't' hanya punya anak kanan 'z'.
    assert bst.delete("t") is True
    assert bst.inorder() == ["c", "m", "z"]


def test_delete_dua_anak_successor_anak_kanan_langsung():
    # Root 'm', successor 't' adalah anak kanan langsung dan punya anak kanan 'z'.
    bst = BST()
    for nama in ["m", "t", "z"]:
        bst.insert(nama, nama)

    assert bst.delete("m") is True
    assert bst.inorder() == ["t", "z"]
    assert bst.height() == 2