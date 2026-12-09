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

    # mendeklarasikan fungsi insert yang akan digunakan pada saat menambahkan node baru pada BST
    def insert(self, name, node=None):
        new_node = BSTNode(name, node) # membuat objek BST Node baru dengan memanggil kelas BSTNode dengan argumen name, dan juga node nya. hasil pemanggilan kelas akan disimpan pada new_node

        # jalur 1, jika tree masih kosong, maka node yang ditambahkan pastinya akan menjadi root node. 
        if self.root = None: # mengecek nilai self.root apakah masih None seperti saat diinisialisasi atau tidak. jika bernilai True, maka:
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

        while current is not None: # cek kondisi apakah kunci pembanding sekarang memiliki nilai None atau bukan, jika bukan:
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

            


        