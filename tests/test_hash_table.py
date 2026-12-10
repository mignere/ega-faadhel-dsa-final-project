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

    # Resize harus terjadi dan load factor tetap di bawah ambang 0.75.
    assert ht.size > 4
    assert ht.count / ht.size <= 0.75


def test_hash_polynomial_anagram_tidak_bertabrakan():
    # Sum-ord lama memberi hash sama untuk "ab" dan "ba".
    ht = HashTable()
    assert ht._hash("ab") != ht._hash("ba")


def test_collision_semua_key_tetap_terbaca():
    ht = HashTable()
    for i in range(40):
        ht.insert(f"/file{i:02d}", f"node {i}")

    assert ht.longest_chain() >= 2 # pasti ada tabrakan pada tabel kecil
    for i in range(40):
        assert ht.get(f"/file{i:02d}") == f"node {i}"
    assert ht.longest_chain() < 8 # setelah resize chain kembali pendek


def test_update_path_tidak_menambah_count():
    ht = HashTable()
    ht.insert("/a", "node lama")
    ht.insert("/a", "node baru")
    assert ht.get("/a") == "node baru"
    assert ht.count == 1


def test_delete_key_tidak_ada_mengembalikan_false():
    ht = HashTable()
    ht.insert("/a", "node A")
    assert ht.delete("/path/fiktif") is False
    assert ht.get("/a") == "node A"
    assert ht.count == 1


    