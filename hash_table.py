# membuat class hash table terlebih dahulu
class HashTable:
    # mendeklarasikan fungsi dengan nama double under (dunder) untuk inisialisasi
    # dengan parameter self dan juga size atau ukuran dari banyaknya bucket yang akan dibuat, nilai default = 4
    def __init__(self, size=4):
        self.size = size # size atau ukuran/banyak bucket yang akan dibuat
        self.count = 0 # akan digunakan untuk perhitungan load factor, counter ini merujuk pada berapa banyak node dari bucket (item/bucket) yang ada. jika ada 1 item pada 4 bucket yang dibuat, maka load factor = 1/4 = 0.25
        self.buckets = [[] for _ in range(self.size)] # membuat list dengan nama buckets, yang isinya list-list kecil bernama bucket dengan jumlah nilai size

    # mendeklarasikan fungsi hash yang digunakan untuk membuat hash digest dari path yang dimasukkan user
    # algoritma hash-nya polynomial: h = h * 31 + ord(char), lalu di-modulus dengan ukuran buckets.
    # penjumlahan ord saja membuat path dengan huruf sama beda urutan (misal "ab" dan "ba") selalu bertabrakan.
    def _hash(self, path):
        h = 0 # menampung hash sementara
        for char in path: # mengakumulasi tiap karakter menjadi satu nilai hash
            h = (h * 31 + ord(char)) % self.size # modulus tiap langkah supaya angka tidak membesar terus
        return h # mengembalikan hash digest dari path

    # mendeklarasikan fungsi resize yang akan dieksekusi bila load factor sudah melebihi 0.75
    # fungsi ini juga akan membesarkan ukuran buckets (dikali 2) dan meng-insert ulang semua item pada buckets dengan size yang baru
    def _resize(self):
        old_buckets = self.buckets # menyimpan snapshot dari buckets lama
        self.size *= 2 # mengalikan 2 nilai size untuk buckets
        self.buckets = [[] for _ in range(self.size)] # membuat ulang buckets dengan nilai size baru
        self.count = 0 # mereset nilai count agar perhitungan load factor tidak terakumulasi dari nilai count pada buckets sebelumnya

        for bucket in old_buckets: # iterasi tiap bucket pada buckets lama
            for path, node in bucket: # tuple unpacking untuk mengambil nilai path dan node pada tiap bucket
                self.insert(path, node) # memasukkan item dari buckets lama ke buckets baru

    # mendeklarasikan fungsi insert yang akan digunakan untuk memasukkan node baru beserta path nya
    def insert(self, path, node):
        index = self._hash(path) # menghitung nilai hash digest dari path yang dimasukkan sebagai argumen oleh user dengan menggunakan fungsi _hash, hasil disimpan sebagai index bucket di mana node akan disimpan
        bucket = self.buckets[index] # mendeklarasikan bucket di mana node akan disimpan

        # jalur update/timpa jika pada path yang dimasukkan user sudah ada node 
        for i, item in enumerate(bucket): # enumerasi tiap item yang ada di bucket dan di-unpack ke variabel i untuk index itemnya dan variabel item untuk path (item[0]) serta node nya (item[1])
            if item[0] == path: # jika nilai path yang dimasukkan user sama dengan data pada item[0] yang merupakan path dari sebuah node, maka
                bucket[i] = (path, node) # isi bucket pada index i dengan tuple bernilai path dan node yang dimasukkan user
                return

        # jalur tambahkan bucket jika pada path yang dimasukkan user belum ada node
        bucket.append((path, node))
        self.count += 1 # menaikkan counter untuk perhitungan load factor

        if(self.count / self.size) > 0.75: # cek apakah load factor saat ini sudah melewati treshold atau tidak (0.75)
            self._resize() # jika nilainya True, maka jalankan resize.

    # mendeklarasikan fungsi get yang akan digunakan untuk mengambil node dari path yang diberikan oleh user
    def get(self, path):
        index = self._hash(path) # menghitung hash digest dari path yang diberikan oleh user
        bucket = self.buckets[index] # mengambil bucket dari buckets dengan index yang sudah dihitung hash digest

        for item in bucket: # iterasi tiap item yang ada di dalam bucket (jika dalam satu bucket sudah berisi lebih dari 1 item (jalur collision/append))
            if item[0] == path: # jika nilai dari item[0] yang merupakan path dari node untuk tiap item dalam sebuah bucket sama dengan path yang diberikan user, maka:
                return item[1] # mengembalikan nilai dari item[1] yang merupakan node dari tiap item dalam sebuah bucket

        return None # jika tidak ketemu maka kembalikan nilai None


    # mendeklarasikan fungsi delete yang akan digunakan untuk menghapus node dari path yang diberikan oleh user
    def delete(self, path):
        index = self._hash(path) # menghitung hash digest
        bucket = self.buckets[index] # mendeklarasikan bucket di mana path tersebut berada

        for i, item in enumerate(bucket): # enumerasi tiap item yang ada di bucket dan di-unpack ke variabel i untuk index itemnya dan variabel item untuk path (item[0]) serta node nya (item[1])
            if item[0] == path: # jika nilai dari item[0] yang merupakan path dari node untuk tiap item dalam sebuah bucket sama dengan path yang diberikan user, maka:
                bucket.pop(i) # hapus item dengan index item i dari bucket
                self.count -= 1 # decuct counter karena berkurang 1 node pada keseluruhan buckets
                return True # mengembalikan nilai True jika operasi delete berhasil

        return False # mengembalikan nilai False jika operasi delete gagal

    # mendeklarasikan fungsi longest_chain untuk menghitung panjang chain terpanjang saat ini (dipakai untuk laporan)
    # dihitung saat dipanggil supaya tetap benar setelah delete atau resize. O(size + count)
    def longest_chain(self):
        terpanjang = 0
        for bucket in self.buckets:
            if len(bucket) > terpanjang:
                terpanjang = len(bucket)
        return terpanjang