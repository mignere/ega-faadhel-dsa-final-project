from hash_table import HashTable

# mendeklarasikan kelas Graph berarah dengan adjacency list buatan sendiri (tanpa library graph)
# dipakai untuk menyimpan relasi containment (folder -> isi) dan relasi symlink (link -> target)
# vertex disimpan pada hash table milik sendiri (path -> daftar tujuan) supaya pencarian vertex O(1),
# karena dengan 10.000 file pencarian linear membuat pembuatan file sangat lambat.
# urutan vertex disimpan terpisah agar penelusuran tetap deterministik tanpa dict/set.
class Graph:
    # membuat fungsi inisialisasi dengan double under (dunder), yakni __init__
    def __init__(self):
        self.adj = HashTable() # path -> list path tujuan edge
        self.order = [] # urutan vertex saat pertama ditambahkan

    # mendeklarasikan fungsi add_vertex untuk menambah vertex baru (diabaikan jika sudah ada)
    def add_vertex(self, path):
        if self.adj.get(path) is not None:
            return False
        self.adj.insert(path, [])
        self.order.append(path)
        return True

    # mendeklarasikan fungsi has_vertex untuk mengecek keberadaan vertex
    def has_vertex(self, path):
        return self.adj.get(path) is not None

    # mendeklarasikan fungsi add_edge untuk menambah edge berarah src -> dst
    def add_edge(self, src, dst):
        tujuan = self.adj.get(src)
        if tujuan is None or self.adj.get(dst) is None: # kedua ujung edge harus sudah menjadi vertex
            return False

        for tetangga in tujuan: # hindari edge ganda
            if tetangga == dst:
                return True

        tujuan.append(dst)
        return True

    # mendeklarasikan fungsi has_edge untuk mengecek edge berarah src -> dst
    def has_edge(self, src, dst):
        tujuan = self.adj.get(src)
        if tujuan is None:
            return False
        for tetangga in tujuan:
            if tetangga == dst:
                return True
        return False

    # mendeklarasikan fungsi remove_edge untuk menghapus edge berarah src -> dst
    def remove_edge(self, src, dst):
        tujuan = self.adj.get(src)
        if tujuan is None:
            return False

        sisa = []
        dihapus = False
        for tetangga in tujuan:
            if tetangga == dst:
                dihapus = True
            else:
                sisa.append(tetangga)

        self.adj.insert(src, sisa) # timpa daftar tujuan dengan versi tanpa edge tersebut
        return dihapus

    # mendeklarasikan fungsi remove_vertex untuk menghapus vertex beserta semua edge yang menyentuhnya
    def remove_vertex(self, path):
        if self.adj.get(path) is None:
            return False

        self.adj.delete(path) # hapus vertex

        sisa = [] # hapus path dari daftar urutan vertex
        for lain in self.order:
            if lain != path:
                sisa.append(lain)
        self.order = sisa

        for lain in self.order: # hapus edge lain yang menunjuk ke vertex yang dihapus
            tujuan = self.adj.get(lain)
            sisa_tujuan = []
            for tetangga in tujuan:
                if tetangga != path:
                    sisa_tujuan.append(tetangga)
            if len(sisa_tujuan) != len(tujuan):
                self.adj.insert(lain, sisa_tujuan)

        return True

    # mendeklarasikan fungsi neighbors untuk mengambil daftar tujuan edge dari sebuah vertex
    def neighbors(self, path):
        tujuan = self.adj.get(path)
        if tujuan is None:
            return []
        return list(tujuan)

    # mendeklarasikan fungsi vertex_count untuk menghitung jumlah vertex
    def vertex_count(self):
        return len(self.order)

    # mendeklarasikan fungsi edge_count untuk menghitung jumlah edge berarah
    def edge_count(self):
        total = 0
        for path in self.order:
            total += len(self.adj.get(path))
        return total

    # mendeklarasikan fungsi all_vertices untuk mengambil semua path vertex
    def all_vertices(self):
        return list(self.order)

    # mendeklarasikan fungsi edges untuk mengambil semua edge sebagai pasangan (src, dst)
    # dipakai check_invariants, supaya pemanggil tidak perlu tahu bentuk penyimpanan internal
    def edges(self):
        hasil = []
        for path in self.order:
            for tujuan in self.adj.get(path):
                hasil.append((path, tujuan))
        return hasil
