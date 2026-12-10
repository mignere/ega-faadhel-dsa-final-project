# mendeklarasikan kelas BSTNode untuk merepresentasikan tiap node pada BST
class BSTNode:
    # mendeklarasikan fungsi inisialisasi dengan double under (dunder) yakni __init__
    def __init__(self, name, node=None):
        self.name = name # nama file atau folder (kunci yang akan dibandingkan pada saat penentuan letak node)
        self.node = node # objek node file atau folder yang disimpan
        self.left = None # child node sebelah kiri dari current node, diinisialisasikan None (left child node adalah node dengan nama lebih kecil secara alfabetis)
        self.right = None # child node sebelah kanan dari current node, diinisialisasikan None (right child node adalah node dengan nama lebih besar secara alfabetis)

# mendeklarasikan kelas BST
class BST:
    # membuat fungsi inisialisasi dengan double under (dunder), yakni __init__
    def __init__(self):
        self.root = None # menginisialisasikan nilai root sebagai kosong.
        self.last_visited = 0 # jumlah node yang dibandingkan pada search terakhir (dipakai untuk eksperimen)

    # mendeklarasikan fungsi insert yang akan digunakan pada saat menambahkan node baru pada BST
    def insert(self, name, node=None):
        new_node = BSTNode(name, node) # membuat objek BST Node baru dengan memanggil kelas BSTNode dengan argumen name, dan juga node nya. hasil pemanggilan kelas akan disimpan pada new_node

        # jalur 1, jika tree masih kosong, maka node yang ditambahkan pastinya akan menjadi root node. 
        if self.root == None: # mengecek nilai self.root apakah masih None seperti saat diinisialisasi atau tidak. jika bernilai True, maka:
            self.root = new_node # ubah nilai self.root menjadi new_node, new_node yang pertama kali dimasukkan akan menjadi root node.
            return True

        current = self.root # menginisialisasi nilai current berupa nilai self.root
        parent = None # menginisialisasi nilai parent saat ini berupa None, karena pada saat ini current-nya adalah root, yang tidak memiliki parent node.

        # mengecek jika nilai current bukan None (akan bernilai True jika sudah ditambahkan root node)
        while current is not None:
            parent = current # memberikan nilai variabel parent dengan nilai current, yang merupakan root node. 
            if name == current.name: # mengecek apakah nilai name yang diberikan user sebagai argumen pada fungsi insert sama dengan nama curent node/node pembanding saat ini.
                return False # menolak jika namanya sama, sesuai dengan aturan pembuatan file/direktori yang tidak mengizinkan adanya duplikat.
            elif name < current.name: # jika nilai ord dari argumen name node baru yang diinsert oleh user lebih kecil dengan key pembanding sekarang/current name, maka:
                current = current.left # nilai current sekarang adalah None. sesuai apa yang diinisialisasi pada kelas BSTNode. 
            else: # selain itu (berarti nilai ord-nya lebih besar)
                current = current.right # nilai current sekarang adalah None. sesuai apa yang diinisialisasi pada kelas BSTNode.

        # setelah nilai current == None, maka tidak masuk kondisi di atas.
        # menempelkan node baru ke kiri ataupun ke kanan. 
        if name < parent.name: # jika nilai ord dari name yang dimasukkan user lebih kecil dari name parent node, maka:
            parent.left = new_node # masukkan node baru ke sebelah kiri parent node
        else: # selain itu (berarti nilai ord-nya lebih besar)
            parent.right = new_node # masukkan node baru ke sebelah kanan parent node

        return True # mengembalikan nilai boolean True jika operasi berjalan lancar

    # mendeklarasikan function search yang akan digunakan untuk mencari letak suatu node dalam BST
    def search(self, name): # mengambil argumen name
        current = self.root # inisialisasi kunci pembanding saat ini, yakni root node.
        self.last_visited = 0 # reset penghitung node yang dikunjungi untuk pencarian ini (dipakai untuk eksperimen)

        while current is not None: # cek kondisi apakah kunci pembanding sekarang memiliki nilai None atau bukan, jika bukan:
            self.last_visited += 1 # satu node dibandingkan pada pencarian ini
            if name == current.name: # cek apakah name yang diberikan user sebagai argumen memiliki nilai ord yang sama dengan nilai current.name? jika iya:
                return current.node # node ketemu, kembalikan current.node ke user
            elif name < current.name: # cek apakah name yang diberikan user sebagai argumen memiliki nilai ord yang lebih kecil dibanding nilai current.name? jika ita:
                current = current.left # traverse pencarian node ke sisi kiri dengan mengubah kunci pembanding sekarang
            else: # selain itu (berarti nilai ord name yang diberikan oleh user lebih besar dibanding current.name, maka:)
                current = current.right # traverse pencarian node ke sisi kanan dengan mengubah kunci pembanding sekarang

        return None # node tidak ditemukan di folder ini.

    # mendeklarasikan function inorder yang akan digunakan untuk menelusuri seluruh node secara terurut (Kiri -> Parent -> Kanan)
    def inorder(self):
        hasil = [] # mendeklarasikan list bernama hasil yang akan menampung hasil nantinya
        stack = [] # mendeklarasikan list bernama stack yang akan bertindak sebagai stack
        current = self.root # inisialisasi kunci pembanding saat ini, yakni root node.

        while current is not None or len(stack) > 0: # cek kondisi apakah nilai current saat ini bukan None atau panjang dari stack > 0, jika salah satunya bernilai True, maka:
            while current is not None: # traverse node ke kiri hingga leaf node (ditandai dengan nilai current = None, makanya menggunakan while hanya jika nilai current != None)
                stack.append(current) # masukkan node saat ini ke stack
                current = current.left # geser ke kiri

            current = stack.pop() # ubah nilai kunci pembanding saat ini dengan hasil pengeluaran dengan prinsip LIFO dari stack yang sudah dibuat sebelumnya.
            hasil.append(current.name) # masukkan name cari current node ke list hasil

            current = current.right # pindah ke cabang kanan

        return hasil 

    # mendeklarasikan fungsi delete yang akan digunakan untuk menghapus sebuah node dari BST.
    # menggunakan 3 jenis skenario, 1. menghapus leaf node, 2. menghapus node dengan 1 child node, 3. menghapus node dengan 2 child node.
    def delete(self, name):
        current = self.root # menginisialisasi nilai current berupa nilai self.root
        parent = None # menginisialisasi nilai parent saat ini, yakni None, karena kunci pembanding saat ini adalah root node

        # mencari node yang ingin dihapus beserta parent node nya
        while current is not None and current.name != name:
            parent = current # mengisi nilai parent sama dengan nilai current 
            if name < current.name: # jika node yang ingin dihapus memiliki nilai ord name yang lebih kecil dibanding name pada kunci pembanding saat ini, maka:
                current = current.left # traverse pencarian node ke sisi kiri dengan mengubah kunci pembanding sekarang
            else: # selain itu (berarti nilai ord name yang diberikan oleh user lebih besar dibanding current.name, maka:)
                current = current.right # traverse pencarian node ke sisi kanan dengan mengubah kunci pembanding sekarang

        if current is None: # jika nilai current ternyata None, maka:
            return False # name tidak ditemukan

        # jalur untuk penghapusan node yang memiliki 2 child node   
        if current.left is not None and current.right is not None: # jika nilai variable current.left dan current.right tidak kosong, maka:
            # cari node yang akan menggantikannya, yakni node terkecil dari sisi kanan right child node
            # nama variabel penampung induk successor harus konsisten (succesor_parent vs successor_parent),
            # kalau tidak, subtree successor yang bukan anak kanan langsung akan hilang.
            successor_parent = current
            successor = current.right
            while successor.left is not None:
                successor_parent = successor
                successor = successor.left

            # overwrite atau ganti data current dengan data successor atau pengganti
            current.name = successor.name
            current.node = successor.node

            # target yang dihapus digantikan posisinya oleh successor/penerus/pengganti
            current = successor
            parent = successor_parent

        # jalur untuk penghapusan node yang memiliki 0 atau 1 child node
        child = current.left if current.left is not None else current.right # memetakan anak dari node tersebut adalah left child node, jika nilainya tidak None, kalau tidak terpenuhi nilai child ambil right child node

        if parent is None:
            self.root = child # node yang dihapus adalah root node
        elif parent.left == current: 
            parent.left  = child
        else:
            parent.right = child
        
        return True 

    # mendeklarasikan function height yang akan digunakan untuk mengetahui level dari BST
    def height(self):
        return self._height_helper(self.root)   
    
    # mendeklarasikan helper function _height_helper yang akan dipanggil oleh function height, untuk membantu menentukan tinggi dari BST
    def _height_helper(self, node):
        # traversal level-order iteratif (list sebagai antrian berindeks).
        # versi rekursif gagal (RecursionError) pada 1.000 nama terurut yang membuat tree degenerasi.
        if node is None:
            return 0

        queue = [node]
        head = 0
        level = 0

        while head < len(queue):
            level += 1
            jumlah_level_ini = len(queue)
            while head < jumlah_level_ini:
                current = queue[head]
                head += 1
                if current.left is not None:
                    queue.append(current.left)
                if current.right is not None:
                    queue.append(current.right)

        return level