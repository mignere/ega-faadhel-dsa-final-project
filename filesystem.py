from node import Node
from hash_table import HashTable
from bst import BST
from btree import BTree
from graph import Graph

# batas atas key B-Tree untuk pencarian ukuran maksimum
BATAS_ATAS = 2 ** 63

# mendeklarasikan kelas FileSystem sebagai satu-satunya tempat yang mengubah semua indeks
# indeks yang dipakai: hash table (path -> node), BST per folder (nama -> node),
# B-Tree (size, node_id) -> path, dan graph berarah (containment + symlink)
class FileSystem:
    # membuat fungsi inisialisasi dengan double under (dunder), yakni __init__
    def __init__(self, btree_order=3):
        self.table = HashTable() # hash table path -> Node, sumber kebenaran keberadaan node
        self.folders = HashTable() # hash table path folder -> BST anak-anak folder tersebut
        self.btree = BTree(btree_order) # indeks ukuran file, order bisa diatur untuk eksperimen
        self.graph = Graph() # graph berarah untuk relasi containment dan symlink
        self.cwd = "/" # folder kerja saat ini
        self.next_id = 1 # penomoran node berikutnya

        akar = Node(0, "/", "/", True, 0) # root filesystem selalu ada
        self.table.insert("/", akar)
        self.folders.insert("/", BST())
        self.graph.add_vertex("/")

    # -------------------- helper path --------------------

    # mendeklarasikan fungsi _split untuk memecah path menjadi potongan nama (potongan kosong dibuang)
    def _split(self, path):
        hasil = []
        for bagian in path.split("/"):
            if bagian != "":
                hasil.append(bagian)
        return hasil

    # mendeklarasikan fungsi normalize untuk mengubah path relatif/absolut menjadi path absolut yang rapi
    # mendukung "." dan ".." supaya perintah cd tetap bisa dipakai seperti shell biasa
    def normalize(self, path):
        if path is None or path == "":
            return self.cwd

        hasil = []
        if not path.startswith("/"): # path relatif dimulai dari folder kerja saat ini
            for bagian in self._split(self.cwd):
                hasil.append(bagian)

        for bagian in self._split(path):
            if bagian == ".":
                continue
            elif bagian == "..":
                if len(hasil) > 0:
                    hasil.pop()
            else:
                hasil.append(bagian)

        if len(hasil) == 0:
            return "/"
        return "/" + "/".join(hasil)

    # mendeklarasikan fungsi _join untuk menggabungkan path folder dengan nama anaknya
    def _join(self, folder, nama):
        if folder == "/":
            return "/" + nama
        return folder + "/" + nama

    # mendeklarasikan fungsi _parent_path untuk mengambil path induk dari sebuah path
    def _parent_path(self, path):
        if path == "/":
            return None
        posisi = path.rfind("/")
        if posisi == 0:
            return "/"
        return path[:posisi]

    # mendeklarasikan fungsi _nama untuk mengambil nama terakhir dari sebuah path
    def _nama(self, path):
        return path[path.rfind("/") + 1:]

    # mendeklarasikan fungsi _node untuk mengambil objek Node dari path
    def _node(self, path):
        return self.table.get(path)

    # mendeklarasikan fungsi _folder_bst untuk mengambil BST anak-anak sebuah folder
    def _folder_bst(self, path):
        return self.folders.get(path)

    # mendeklarasikan fungsi _cek_induk untuk memastikan folder induk ada dan benar-benar folder
    def _cek_induk(self, path):
        induk = self._parent_path(path)
        node_induk = self._node(induk)
        if node_induk is None:
            return "error: folder induk '%s' tidak ada" % induk
        if not node_induk.is_dir:
            return "error: '%s' bukan folder" % induk
        return None

    # -------------------- perintah --------------------

    # mendeklarasikan fungsi mkdir untuk membuat folder baru
    def mkdir(self, path):
        p = self.normalize(path)
        if self._node(p) is not None:
            return "error: '%s' sudah ada" % p

        pesan = self._cek_induk(p)
        if pesan is not None:
            return pesan

        induk = self._parent_path(p)
        nama = self._nama(p)
        node = Node(self.next_id, nama, p, True, 0)
        self.next_id += 1

        self.table.insert(p, node) # daftarkan di hash table
        self.folders.insert(p, BST()) # siapkan BST kosong untuk isi folder
        self.graph.add_vertex(p) # daftarkan vertex baru
        self._folder_bst(induk).insert(nama, node) # daftarkan di BST folder induk
        self.graph.add_edge(induk, p) # edge containment induk -> folder baru

        return "folder '%s' dibuat" % p

    # mendeklarasikan fungsi touch untuk membuat file baru dengan ukuran tertentu
    def touch(self, path, size=0):
        p = self.normalize(path)
        if self._node(p) is not None:
            return "error: '%s' sudah ada" % p
        if size < 0:
            return "error: ukuran tidak boleh negatif"

        pesan = self._cek_induk(p)
        if pesan is not None:
            return pesan

        induk = self._parent_path(p)
        nama = self._nama(p)
        node = Node(self.next_id, nama, p, False, size)
        self.next_id += 1

        self.table.insert(p, node) # daftarkan di hash table
        self.btree.insert((size, node.id), p) # daftarkan di indeks ukuran
        self.graph.add_vertex(p)
        self._folder_bst(induk).insert(nama, node)
        self.graph.add_edge(induk, p)

        return "file '%s' dibuat (%d B)" % (p, size)

    # mendeklarasikan fungsi cd untuk berpindah folder kerja
    def cd(self, path):
        p = self.normalize(path)
        node = self._node(p)
        if node is None:
            return "error: '%s' tidak ada" % p
        if node.is_link:
            return "error: '%s' adalah link, bukan folder" % p
        if not node.is_dir:
            return "error: '%s' bukan folder" % p

        self.cwd = p
        return "sekarang di %s" % p

    # mendeklarasikan fungsi ls untuk menampilkan isi folder secara terurut (memakai inorder BST)
    def ls(self, path=None):
        p = self.normalize(path if path is not None else self.cwd)
        node = self._node(p)
        if node is None:
            return "error: '%s' tidak ada" % p
        if not node.is_dir:
            return "error: '%s' bukan folder" % p

        baris = []
        for nama in self._folder_bst(p).inorder(): # inorder BST sudah terurut alfabetis
            anak = self._node(self._join(p, nama))
            if anak is None:
                continue
            if anak.is_link:
                keterangan = " -> " + anak.target
                if self._node(anak.target) is None:
                    keterangan += " (broken)"
                baris.append(nama + keterangan)
            elif anak.is_dir:
                baris.append(nama + "/")
            else:
                baris.append("%s (%d B)" % (nama, anak.size))

        if len(baris) == 0:
            return "(kosong)"
        return "\n".join(baris)

    # mendeklarasikan fungsi stat untuk menampilkan detail satu node
    def stat(self, path):
        p = self.normalize(path)
        node = self._node(p)
        if node is None:
            return "error: '%s' tidak ada" % p

        baris = ["path: " + p, "tipe: " + node.tipe(), "ukuran: %d B" % node.size, "id: %d" % node.id]
        if node.is_link:
            baris.append("target: " + node.target)
            if self._node(node.target) is None:
                baris.append("status: broken (target sudah tidak ada)")
            else:
                baris.append("status: ok")
        return "\n".join(baris)

    # mendeklarasikan fungsi ln untuk membuat symlink baru yang menunjuk ke target
    def ln(self, target, name):
        t = self.normalize(target)
        p = self.normalize(name)

        if self._node(t) is None:
            return "error: target '%s' tidak ada" % t
        if self._node(p) is not None:
            return "error: '%s' sudah ada" % p

        pesan = self._cek_induk(p)
        if pesan is not None:
            return pesan

        induk = self._parent_path(p)
        nama = self._nama(p)
        node = Node(self.next_id, nama, p, False, 0)
        node.is_link = True
        node.target = t
        self.next_id += 1

        self.table.insert(p, node) # link tidak masuk B-Tree karena bukan file berukuran
        self.graph.add_vertex(p)
        self.graph.add_edge(p, t) # edge symlink link -> target
        self._folder_bst(induk).insert(nama, node)
        self.graph.add_edge(induk, p) # edge containment induk -> link

        return "link '%s' -> '%s' dibuat" % (p, t)

    # mendeklarasikan fungsi tree untuk menampilkan struktur folder secara rekursif
    def tree(self, path=None, follow_links=False):
        akar = self.normalize(path if path is not None else self.cwd)
        node = self._node(akar)
        if node is None:
            return "error: '%s' tidak ada" % akar
        if not node.is_dir:
            return "error: '%s' bukan folder" % akar

        baris = [akar if akar == "/" else akar + "/"]
        self._tree_walk(akar, 1, follow_links, [akar], baris)
        return "\n".join(baris)

    # helper rekursif untuk tree, stack dipakai untuk mendeteksi siklus symlink
    def _tree_walk(self, folder, depth, follow_links, stack, baris):
        indentasi = "  " * depth
        for nama in self._folder_bst(folder).inorder():
            p = self._join(folder, nama)
            node = self._node(p)
            if node is None:
                continue

            if node.is_link:
                label = "%s- %s -> %s" % (indentasi, nama, node.target)
                if self._node(node.target) is None:
                    baris.append(label + " [broken]")
                elif not follow_links:
                    baris.append(label)
                elif node.target in stack:
                    baris.append(label + " [cycle]")
                else:
                    baris.append(label)
                    if self._node(node.target).is_dir:
                        self._tree_walk(node.target, depth + 1, follow_links, stack + [node.target], baris)
            elif node.is_dir:
                baris.append(indentasi + "- " + nama + "/")
                self._tree_walk(p, depth + 1, follow_links, stack + [p], baris)
            else:
                baris.append("%s- %s (%d B)" % (indentasi, nama, node.size))

    # mendeklarasikan fungsi find untuk mencari file pada rentang ukuran (inklusif)
    def find(self, ukuran_min, ukuran_max):
        if ukuran_min > ukuran_max: # terima urutan terbalik tanpa error
            ukuran_min, ukuran_max = ukuran_max, ukuran_min

        hasil = self.btree.range_search((ukuran_min, -1), (ukuran_max, BATAS_ATAS))
        baris = []
        for key, path in hasil:
            node = self._node(path)
            if node is None or not node.is_file(): # lewati entri basi bila ada
                continue
            baris.append("%s (%d B)" % (path, node.size))

        baris.sort()
        if len(baris) == 0:
            return "(tidak ada file pada rentang ukuran itu)"
        return "\n".join(baris)

    # mendeklarasikan fungsi rm untuk menghapus file atau link (folder ditolak)
    def rm(self, path):
        p = self.normalize(path)
        if p == "/":
            return "error: root tidak bisa dihapus"

        node = self._node(p)
        if node is None:
            return "error: '%s' tidak ada" % p
        if node.is_dir:
            return "error: '%s' adalah folder, rm hanya untuk file atau link" % p

        induk = self._parent_path(p)
        nama = self._nama(p)

        if node.is_file():
            self.btree.delete((node.size, node.id)) # lazy delete pada indeks ukuran
        self.table.delete(p) # hapus dari hash table
        self.graph.remove_vertex(p) # hapus vertex beserta edge yang menyentuhnya
        self._folder_bst(induk).delete(nama) # hapus dari BST folder induk

        return "'%s' dihapus" % p

    # -------------------- pengecekan konsistensi --------------------

    # mendeklarasikan fungsi check_invariants untuk memastikan semua indeks tetap sinkron
    # mengembalikan list masalah; list kosong berarti semua indeks konsisten
    def check_invariants(self):
        masalah = []

        # 1. load factor hash table tidak boleh melewati 0.75
        if self.table.count / self.table.size > 0.75:
            masalah.append("load factor hash table %d/%d melewati 0.75" % (self.table.count, self.table.size))

        # 2. setiap node di hash table harus punya entri di BST folder induk, B-Tree, dan graph
        jumlah_tabel = 0
        jumlah_file = 0
        jumlah_folder = 0
        for bucket in self.table.buckets:
            for path, node in bucket:
                jumlah_tabel += 1

                if node.path != path:
                    masalah.append("node '%s' menyimpan path yang berbeda: '%s'" % (path, node.path))
                if not self.graph.has_vertex(path):
                    masalah.append("node '%s' tidak ada di graph" % path)

                if node.is_dir:
                    jumlah_folder += 1
                    if self._folder_bst(path) is None:
                        masalah.append("folder '%s' tidak punya BST anak" % path)
                elif node.is_link:
                    if node.target is None:
                        masalah.append("link '%s' tidak punya target" % path)
                    elif self._node(node.target) is not None and not self.graph.has_edge(path, node.target):
                        masalah.append("edge symlink '%s' -> '%s' tidak ada" % (path, node.target))
                else:
                    jumlah_file += 1
                    if self.btree.search((node.size, node.id)) != path:
                        masalah.append("file '%s' tidak ada di B-Tree" % path)

                if path != "/":
                    induk = self._parent_path(path)
                    if not self.graph.has_edge(induk, path):
                        masalah.append("edge containment '%s' -> '%s' tidak ada" % (induk, path))
                    bst_induk = self._folder_bst(induk)
                    if bst_induk is None or bst_induk.search(node.name) is not node:
                        masalah.append("node '%s' tidak ada di BST folder '%s'" % (path, induk))

        if jumlah_tabel != self.table.count:
            masalah.append("count hash table %d tidak cocok dengan isi %d" % (self.table.count, jumlah_tabel))

        # 3. setiap BST folder harus cocok dengan edge containment pada graph
        for bucket in self.folders.buckets:
            for path, bst in bucket:
                if self._node(path) is None:
                    masalah.append("BST folder '%s' tertinggal tanpa node" % path)
                    continue
                nama_anak = bst.inorder()
                if len(nama_anak) != len(self.graph.neighbors(path)):
                    masalah.append("jumlah anak '%s' di BST %d tidak sama dengan graph %d" % (path, len(nama_anak), len(self.graph.neighbors(path))))
                for nama in nama_anak:
                    anak = self._node(self._join(path, nama))
                    if anak is None or anak.name != nama:
                        masalah.append("anak '%s' pada BST folder '%s' tidak cocok" % (nama, path))

        # 4. isi B-Tree harus tepat berisi semua file yang masih ada
        entri = self.btree.entries()
        if len(entri) != self.btree.count:
            masalah.append("count B-Tree %d tidak cocok dengan entri aktif %d" % (self.btree.count, len(entri)))
        if len(entri) != jumlah_file:
            masalah.append("jumlah entri B-Tree %d tidak sama dengan jumlah file %d" % (len(entri), jumlah_file))
        for key, path in entri:
            node = self._node(path)
            if node is None or not node.is_file():
                masalah.append("B-Tree menyimpan key untuk path yang bukan file: '%s'" % path)
            elif key != (node.size, node.id):
                masalah.append("key B-Tree %s tidak cocok dengan file '%s'" % (str(key), path))

        # 5. graph harus mencerminkan node yang ada, tanpa edge menggantung
        if self.graph.vertex_count() != jumlah_tabel:
            masalah.append("jumlah vertex graph %d tidak sama dengan jumlah node %d" % (self.graph.vertex_count(), jumlah_tabel))
        for sumber, tujuan in self.graph.edges():
            if not self.graph.has_vertex(tujuan):
                masalah.append("edge menggantung '%s' -> '%s'" % (sumber, tujuan))

        # 6. folder kerja harus ada dan berupa folder
        node_cwd = self._node(self.cwd)
        if node_cwd is None or not node_cwd.is_dir:
            masalah.append("cwd '%s' tidak valid" % self.cwd)

        return masalah
