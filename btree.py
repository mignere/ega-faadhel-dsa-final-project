# mendeklarasikan kelas BTreeNode untuk merepresentasikan satu node pada B-Tree
class BTreeNode:
    # mendeklarasikan fungsi inisialisasi dengan double under (dunder), yakni __init__
    def __init__(self, leaf=True):
        self.leaf = leaf # True jika node ini adalah leaf (tidak punya children)
        self.keys = [] # daftar key terurut, pada proyek ini key berbentuk tuple (size, node_id)
        self.values = [] # daftar nilai sejajar dengan keys, berisi path file
        self.deleted = [] # penanda lazy delete sejajar dengan keys, True berarti key dianggap terhapus
        self.children = [] # daftar child node (kosong jika leaf)

# mendeklarasikan kelas BTree dengan order yang bisa diatur (dipakai untuk eksperimen order 3, 16, 128)
class BTree:
    # membuat fungsi inisialisasi dengan double under (dunder), yakni __init__
    # order = jumlah maksimum key dalam satu node. node dipecah (split) saat jumlah key mencapai order.
    def __init__(self, order=3):
        if order < 3: # order 3 adalah minimum supaya split tetap punya key di kiri dan kanan
            raise ValueError("order B-Tree minimal 3")
        self.order = order # kapasitas maksimum key per node
        self.root = BTreeNode(True) # tree baru selalu dimulai dari satu leaf kosong
        self.count = 0 # jumlah key aktif (belum di-lazy delete)
        self.last_visited = 0 # jumlah node B-Tree yang dikunjungi pada range_search terakhir (untuk eksperimen)

    # mendeklarasikan fungsi height untuk mengetahui banyak level B-Tree
    def height(self):
        level = 1
        current = self.root
        while not current.leaf: # semua leaf pada B-Tree berada di level yang sama, cukup ikuti child paling kiri
            current = current.children[0]
            level += 1
        return level

    # mendeklarasikan fungsi _child_index untuk menentukan child mana yang harus ditelusuri
    def _child_index(self, node, key):
        posisi = 0
        while posisi < len(node.keys) and key >= node.keys[posisi]:
            posisi += 1
        return posisi

    # mendeklarasikan fungsi _split untuk memecah child yang penuh dan menaikkan key median ke parent
    def _split(self, parent, index):
        child = parent.children[index]
        median = len(child.keys) // 2 # key tengah yang akan naik ke parent
        kanan = BTreeNode(child.leaf) # node baru berisi separuh key di sebelah kanan median

        kanan.keys = child.keys[median + 1:] # ambil key setelah median
        kanan.values = child.values[median + 1:] # ambil nilai setelah median
        kanan.deleted = child.deleted[median + 1:] # penanda lazy delete ikut dipindahkan

        if not child.leaf: # jika child punya anak, separuh anak kanan juga dipindahkan
            kanan.children = child.children[median + 1:]
            child.children = child.children[:median + 1]

        naik_key = child.keys[median] # key yang naik ke parent
        naik_value = child.values[median] # nilai yang naik ke parent
        naik_deleted = child.deleted[median] # status lazy delete dari key yang naik

        child.keys = child.keys[:median] # sisa key di kiri median
        child.values = child.values[:median]
        child.deleted = child.deleted[:median]

        parent.keys.insert(index, naik_key) # sisipkan key median ke parent
        parent.values.insert(index, naik_value)
        parent.deleted.insert(index, naik_deleted)
        parent.children.insert(index + 1, kanan) # child baru diletakkan tepat di kanan median

    # mendeklarasikan fungsi insert untuk menambahkan pasangan key dan value ke B-Tree
    def insert(self, key, value=None):
        if len(self.root.keys) >= self.order: # root penuh, tree bertambah tinggi satu level
            akar_baru = BTreeNode(False)
            akar_baru.children.append(self.root)
            self._split(akar_baru, 0)
            self.root = akar_baru

        node = self.root
        while not node.leaf: # telusuri ke leaf, sambil memecah child yang penuh
            posisi = self._child_index(node, key)
            if len(node.children[posisi].keys) >= self.order:
                self._split(node, posisi)
                if key >= node.keys[posisi]: # setelah split, key yang lebih besar masuk ke node kanan
                    posisi += 1
            node = node.children[posisi]

        posisi = 0 # cari posisi sisip yang tetap terurut di dalam leaf
        while posisi < len(node.keys) and node.keys[posisi] < key:
            posisi += 1
        if posisi < len(node.keys) and node.keys[posisi] == key: # tolak key duplikat
            return False
        node.keys.insert(posisi, key)
        node.values.insert(posisi, value)
        node.deleted.insert(posisi, False)
        self.count += 1
        return True

    # mendeklarasikan fungsi search untuk mencari nilai dari sebuah key
    def search(self, key):
        self.last_visited = 0
        node = self.root

        while node is not None:
            self.last_visited += 1 # satu node B-Tree dikunjungi
            posisi = 0
            while posisi < len(node.keys) and node.keys[posisi] < key:
                posisi += 1

            if posisi < len(node.keys) and node.keys[posisi] == key:
                if node.deleted[posisi]: # key sudah dihapus secara lazy
                    return None
                return node.values[posisi]

            if node.leaf:
                return None
            node = node.children[posisi]

        return None

    # mendeklarasikan fungsi delete dengan lazy delete: key hanya ditandai, struktur tree tidak diubah
    def delete(self, key):
        node = self.root

        while node is not None:
            posisi = 0
            while posisi < len(node.keys) and node.keys[posisi] < key:
                posisi += 1

            if posisi < len(node.keys) and node.keys[posisi] == key:
                if node.deleted[posisi]: # sudah pernah dihapus
                    return False
                node.deleted[posisi] = True # tandai terhapus, key tetap menempati slotnya
                self.count -= 1
                return True

            if node.leaf:
                return False
            node = node.children[posisi]

        return False

    # mendeklarasikan fungsi range_search untuk mencari semua key pada rentang lo sampai hi (inklusif)
    def range_search(self, lo, hi):
        self.last_visited = 0
        hasil = []
        self._range_search(self.root, lo, hi, hasil)
        return hasil

    # helper rekursif untuk range_search, memangkas subtree yang berada di luar rentang
    def _range_search(self, node, lo, hi, hasil):
        self.last_visited += 1 # satu node B-Tree dikunjungi
        jumlah = len(node.keys)

        for i in range(jumlah):
            if not node.leaf and node.keys[i] >= lo: # child kiri berisi key yang lebih kecil dari keys[i]
                self._range_search(node.children[i], lo, hi, hasil)

            if node.keys[i] > hi: # key dan semua key setelahnya sudah melewati batas atas
                return

            if node.keys[i] >= lo and not node.deleted[i]:
                hasil.append((node.keys[i], node.values[i]))

        if not node.leaf: # child paling kanan berisi key yang lebih besar dari key terakhir
            self._range_search(node.children[jumlah], lo, hi, hasil)

    # mendeklarasikan fungsi entries untuk mengambil semua key aktif (dipakai check_invariants)
    def entries(self):
        hasil = []
        self._collect(self.root, hasil)
        return hasil

    # helper rekursif untuk mengumpulkan seluruh key yang belum dihapus
    def _collect(self, node, hasil):
        for i in range(len(node.keys)):
            if not node.leaf:
                self._collect(node.children[i], hasil)
            if not node.deleted[i]:
                hasil.append((node.keys[i], node.values[i]))
        if not node.leaf:
            self._collect(node.children[len(node.keys)], hasil)
