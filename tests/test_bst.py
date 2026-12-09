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