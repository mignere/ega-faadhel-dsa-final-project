# mendeklarasikan kelas Node untuk merepresentasikan satu file, folder, atau link pada filesystem virtual
class Node:
    # membuat fungsi inisialisasi dengan double under (dunder), yakni __init__
    def __init__(self, node_id, name, path, is_dir, size=0):
        self.id = node_id # nomor unik node, dipakai sebagai bagian key B-Tree (size, node_id)
        self.name = name # nama node saja (tanpa path), dipakai sebagai key pada BST folder
        self.path = path # path lengkap node, dipakai sebagai key pada hash table
        self.is_dir = is_dir # True jika node adalah folder
        self.size = size # ukuran file dalam byte, folder dan link bernilai 0
        self.is_link = False # True jika node adalah symlink
        self.target = None # path tujuan symlink, hanya dipakai jika is_link bernilai True

    # mendeklarasikan fungsi is_file untuk mengecek apakah node adalah file biasa (bukan folder dan bukan link)
    def is_file(self):
        return not self.is_dir and not self.is_link

    # mendeklarasikan fungsi tipe untuk mengambil nama tipe node sebagai teks
    def tipe(self):
        if self.is_link:
            return "link"
        if self.is_dir:
            return "folder"
        return "file"
