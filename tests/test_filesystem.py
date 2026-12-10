import pytest

from filesystem import FileSystem


# helper untuk menyiapkan filesystem berisi folder dan file
def fs_awal(order=3):
    fs = FileSystem(order)
    fs.mkdir("/docs")
    fs.mkdir("/docs/laporan")
    fs.touch("/docs/a.txt", 10)
    fs.touch("/docs/b.txt", 100)
    fs.touch("/docs/laporan/c.txt", 1000)
    return fs


def test_mkdir_touch_dan_ls_terurut():
    fs = FileSystem()
    assert "dibuat" in fs.mkdir("/docs")
    assert "dibuat" in fs.touch("/docs/a.txt", 10)
    assert "dibuat" in fs.touch("/docs/zeta.txt", 5)
    assert "dibuat" in fs.mkdir("/docs/arsip")

    assert fs.ls("/docs") == "a.txt (10 B)\narsip/\nzeta.txt (5 B)"
    assert "sudah ada" in fs.mkdir("/docs")
    assert "sudah ada" in fs.touch("/docs/a.txt", 1)
    assert fs.ls("/") == "docs/"


def test_mkdir_dan_touch_menolak_induk_tidak_valid():
    fs = FileSystem()
    assert "tidak ada" in fs.touch("/hilang/file.txt", 1)
    fs.touch("/file.txt", 1)
    assert "bukan folder" in fs.mkdir("/file.txt/sub")
    assert "boleh negatif" in fs.touch("/negatif.txt", -1)
    assert fs.ls("/") == "file.txt (1 B)"


def test_cd_relatif_dan_parent():
    fs = fs_awal()
    assert "sekarang di /docs" in fs.cd("/docs")
    assert fs.cwd == "/docs"

    fs.cd("laporan")
    assert fs.cwd == "/docs/laporan"

    fs.cd("..")
    assert fs.cwd == "/docs"

    fs.cd("../..")
    assert fs.cwd == "/"

    assert "bukan folder" in fs.cd("/docs/a.txt")
    assert "tidak ada" in fs.cd("/tidak_ada")
    assert fs.cwd == "/"


def test_ls_dan_stat():
    fs = fs_awal()
    assert "laporan/" in fs.ls("/docs")
    assert "bukan folder" in fs.ls("/docs/a.txt")
    assert "tidak ada" in fs.ls("/tidak_ada")

    detail = fs.stat("/docs/a.txt")
    assert "tipe: file" in detail
    assert "ukuran: 10 B" in detail

    detail_folder = fs.stat("/docs")
    assert "tipe: folder" in detail_folder
    assert "ukuran: 0 B" in detail_folder

    assert "tidak ada" in fs.stat("/tidak_ada")
    assert fs.ls("/docs/laporan") == "c.txt (1000 B)"


def test_ln_link_broken_setelah_target_dihapus():
    fs = fs_awal()
    assert "dibuat" in fs.ln("/docs/a.txt", "/docs/link_a")
    assert "sudah ada" in fs.ln("/docs/a.txt", "/docs/link_a")
    assert "tidak ada" in fs.ln("/docs/hilang.txt", "/docs/link_hilang")

    assert "link_a -> /docs/a.txt" in fs.ls("/docs")
    assert "status: ok" in fs.stat("/docs/link_a")

    fs.rm("/docs/a.txt")
    assert "link_a -> /docs/a.txt (broken)" in fs.ls("/docs")
    assert "status: broken" in fs.stat("/docs/link_a")
    assert fs.check_invariants() == []


def test_tree_dan_follow_links_tanpa_siklus():
    fs = fs_awal()
    fs.ln("/docs/laporan", "/docs/ke_laporan")

    pohon = fs.tree("/docs")
    assert pohon.splitlines()[0] == "/docs/"
    assert "  - laporan/" in pohon
    assert "    - c.txt (1000 B)" in pohon
    assert "  - ke_laporan -> /docs/laporan" in pohon

    ikuti = fs.tree("/docs", True)
    assert "- c.txt (1000 B)" in ikuti
    assert "[cycle]" not in ikuti
    # target ikut ditelusuri, jadi c.txt muncul dua kali (asli dan lewat link)
    assert ikuti.count("c.txt (1000 B)") == 2


def test_tree_follow_links_mendeteksi_siklus():
    fs = FileSystem()
    fs.mkdir("/a")
    fs.mkdir("/a/b")
    fs.ln("/a", "/a/b/balik")

    pohon = fs.tree("/a", True)
    assert "- b/" in pohon
    assert "- balik -> /a [cycle]" in pohon

    assert fs.check_invariants() == []


def test_tree_link_putus_ditandai_broken():
    fs = FileSystem()
    fs.touch("/x.txt", 7)
    fs.ln("/x.txt", "/link_x")
    fs.rm("/x.txt")

    pohon = fs.tree("/", True)
    assert "- link_x -> /x.txt [broken]" in pohon
    assert "Traceback" not in pohon


def test_find_rentang_inklusif():
    fs = fs_awal()
    assert fs.find(10, 100) == "/docs/a.txt (10 B)\n/docs/b.txt (100 B)"
    assert fs.find(100, 100) == "/docs/b.txt (100 B)"
    assert fs.find(11, 99) == "(tidak ada file pada rentang ukuran itu)"
    assert fs.find(1000, 10) == fs.find(10, 1000)

    fs.rm("/docs/b.txt")
    assert fs.find(10, 100) == "/docs/a.txt (10 B)"


def test_rm_file_memperbarui_semua_indeks():
    fs = fs_awal()
    assert fs.check_invariants() == []

    assert "'/docs/a.txt' dihapus" in fs.rm("/docs/a.txt")
    assert fs.ls("/docs") == "b.txt (100 B)\nlaporan/"
    assert fs.find(10, 10) == "(tidak ada file pada rentang ukuran itu)"
    assert fs.check_invariants() == []

    assert "tidak ada" in fs.rm("/docs/a.txt")
    assert "folder" in fs.rm("/docs")
    assert "root" in fs.rm("/")


def test_rm_link_tidak_menghapus_target():
    fs = fs_awal()
    fs.ln("/docs/a.txt", "/docs/link_a")
    fs.rm("/docs/link_a")

    assert "a.txt (10 B)" in fs.ls("/docs")
    assert fs.find(10, 10) == "/docs/a.txt (10 B)"
    assert fs.check_invariants() == []


def test_check_invariants_menemukan_indeks_rusak():
    fs = fs_awal()
    fs.btree.insert((999, 12345), "/hantu.txt")  # entri palsu pada indeks ukuran

    masalah = fs.check_invariants()
    assert len(masalah) > 0
    assert any("B-Tree" in teks for teks in masalah)


def test_check_invariants_menemukan_bst_folder_kotor():
    fs = fs_awal()
    fs._folder_bst("/docs").insert("hantu.txt", None)  # BST folder tidak sinkron

    masalah = fs.check_invariants()
    assert len(masalah) > 0


def test_check_invariants_menemukan_edge_symlink_hilang():
    fs = fs_awal()
    fs.ln("/docs/a.txt", "/docs/link_a")
    assert fs.check_invariants() == []

    fs.graph.remove_edge("/docs/link_a", "/docs/a.txt")  # rusak edge symlink saja
    masalah = fs.check_invariants()
    assert len(masalah) > 0
    assert any("symlink" in teks for teks in masalah)


def test_banyak_file_tetap_konsisten():
    fs = FileSystem()
    fs.mkdir("/data")
    for i in range(200):
        assert "dibuat" in fs.touch("/data/file%03d.txt" % i, i)
    assert fs.check_invariants() == []
    assert fs.find(0, 50).count("\n") == 50  # 51 file pada rentang 0..50

    for i in range(0, 200, 3):
        fs.rm("/data/file%03d.txt" % i)
    assert fs.check_invariants() == []
