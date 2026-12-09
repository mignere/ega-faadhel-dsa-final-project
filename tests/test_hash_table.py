import pytest
from hash_table import HashTable

def test_insert_lalu_ambil_data():
    ht = HashTable()
    ht.insert("/docs/a.txt", "node1")
    assert ht.get("/docs/a.txt") == "node1"

def test_key_hilang_mengembalikan_none():
    ht = HashTable()
    assert ht.get("/path/fiktif") is None

def test_fungsi_delete_menghapus_key():
    ht = HashTable()
    ht.insert("/a", "node A")
    ht.delete("/a")
    assert ht.get("/a") is None

def test_banyak_insertion_resize_aman():
    ht = HashTable()
    for i in range(100):
        ht.insert(f"/file/{i}", f"node {i}")
    for i in range(100):
        assert ht.get(f"/file/{i}") == f"node {i}"


    