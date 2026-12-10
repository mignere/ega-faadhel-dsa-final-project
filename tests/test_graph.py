import pytest

from graph import Graph


def test_vertex_dan_edge_dasar():
    g = Graph()
    assert g.add_vertex("/") is True
    assert g.add_vertex("/a") is True
    assert g.add_vertex("/a") is False  # duplikat diabaikan

    assert g.add_edge("/", "/a") is True
    assert g.add_edge("/", "/a") is True  # edge ganda tidak ditambah dua kali
    assert g.has_edge("/", "/a") is True
    assert g.has_edge("/a", "/") is False  # graf berarah

    assert g.vertex_count() == 2
    assert g.edge_count() == 1
    assert g.neighbors("/") == ["/a"]
    assert g.edges() == [("/", "/a")]
    assert g.all_vertices() == ["/", "/a"]


def test_edge_ke_vertex_tidak_ada_ditolak():
    g = Graph()
    g.add_vertex("/")
    assert g.add_edge("/", "/hilang") is False
    assert g.edge_count() == 0


def test_remove_vertex_menghapus_edge_masuk():
    g = Graph()
    for path in ["/", "/a", "/a/b", "/c"]:
        g.add_vertex(path)
    g.add_edge("/", "/a")
    g.add_edge("/a", "/a/b")
    g.add_edge("/a/b", "/c")  # symlink ke luar folder
    g.add_edge("/c", "/a")

    assert g.remove_vertex("/a") is True
    assert g.has_vertex("/a") is False
    assert g.has_edge("/", "/a") is False
    assert g.has_edge("/a", "/a/b") is False
    assert g.has_edge("/c", "/a") is False
    assert g.has_edge("/a/b", "/c") is True  # edge lain tetap utuh
    assert g.remove_vertex("/a") is False


def test_remove_edge_dan_all_vertices():
    g = Graph()
    g.add_vertex("/")
    g.add_vertex("/a")
    g.add_edge("/", "/a")

    assert g.remove_edge("/", "/a") is True
    assert g.remove_edge("/", "/a") is False
    assert g.neighbors("/") == []
    assert sorted(g.all_vertices()) == ["/", "/a"]
    assert g.neighbors("/tidak_ada") == []
