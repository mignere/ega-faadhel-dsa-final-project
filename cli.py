from filesystem import FileSystem

# teks bantuan yang ditampilkan oleh perintah help
BANTUAN = """perintah yang tersedia:
  mkdir <path>                     membuat folder
  touch <nama> --size <n>          membuat file dengan ukuran n byte
  cd <path>                        pindah folder (mendukung '.' dan '..')
  ls [path]                        tampilkan isi folder secara terurut
  stat <path>                      detail satu file, folder, atau link
  ln <target> <nama>               membuat symlink ke target
  tree [path] [--follow-links]     tampilkan struktur folder
  find --size <min>..<max>         cari file pada rentang ukuran (inklusif)
  find --size <min> <max>          bentuk lain perintah yang sama
  rm <path>                        hapus file atau link (folder ditolak)
  help                             tampilkan bantuan ini
  exit                             keluar"""

# mendeklarasikan kelas CLI sebagai lapisan antarmuka teks di atas FileSystem
class CLI:
    # membuat fungsi inisialisasi dengan double under (dunder), yakni __init__
    def __init__(self, fs=None):
        self.fs = fs if fs is not None else FileSystem()

    # mendeklarasikan fungsi run_line untuk menjalankan satu baris perintah dan mengembalikan teks keluaran
    # semua kesalahan dikembalikan sebagai teks "error: ..." supaya program tidak berhenti (tanpa traceback)
    def run_line(self, baris):
        bagian = baris.strip().split()
        if len(bagian) == 0:
            return ""

        perintah = bagian[0]

        if perintah == "mkdir":
            if len(bagian) != 2:
                return "error: pemakaian mkdir <path>"
            return self.fs.mkdir(bagian[1])

        elif perintah == "touch":
            return self._touch(bagian)

        elif perintah == "cd":
            if len(bagian) != 2:
                return "error: pemakaian cd <path>"
            return self.fs.cd(bagian[1])

        elif perintah == "ls":
            if len(bagian) > 2:
                return "error: pemakaian ls [path]"
            if len(bagian) == 2:
                return self.fs.ls(bagian[1])
            return self.fs.ls()

        elif perintah == "stat":
            if len(bagian) != 2:
                return "error: pemakaian stat <path>"
            return self.fs.stat(bagian[1])

        elif perintah == "ln":
            if len(bagian) != 3:
                return "error: pemakaian ln <target> <nama>"
            return self.fs.ln(bagian[1], bagian[2])

        elif perintah == "tree":
            return self._tree(bagian)

        elif perintah == "find":
            return self._find(bagian)

        elif perintah == "rm":
            if len(bagian) != 2:
                return "error: pemakaian rm <path>"
            return self.fs.rm(bagian[1])

        elif perintah == "help":
            return BANTUAN

        elif perintah == "exit" or perintah == "quit":
            return "keluar"

        return "error: perintah '%s' tidak dikenal (ketik help)" % perintah

    # mendeklarasikan fungsi _touch untuk membaca bentuk touch <nama> --size <n>
    def _touch(self, bagian):
        if len(bagian) < 2:
            return "error: pemakaian touch <nama> --size <n>"

        nama = bagian[1]
        ukuran = 0
        if len(bagian) > 2:
            if bagian[2] != "--size" or len(bagian) != 4:
                return "error: pemakaian touch <nama> --size <n>"
            try:
                ukuran = int(bagian[3])
            except ValueError:
                return "error: ukuran harus angka bulat"

        return self.fs.touch(nama, ukuran)

    # mendeklarasikan fungsi _tree untuk membaca bentuk tree [path] [--follow-links]
    def _tree(self, bagian):
        ikuti_link = False
        path = None

        for argumen in bagian[1:]:
            if argumen == "--follow-links":
                ikuti_link = True
            elif path is None:
                path = argumen
            else:
                return "error: pemakaian tree [path] [--follow-links]"

        return self.fs.tree(path, ikuti_link)

    # mendeklarasikan fungsi _find untuk membaca dua bentuk find --size
    def _find(self, bagian):
        argumen = bagian[1:]
        if len(argumen) > 0 and argumen[0] == "--size":
            argumen = argumen[1:]

        if len(argumen) == 1 and ".." in argumen[0]: # bentuk <min>..<max>
            potongan = argumen[0].split("..")
            if len(potongan) != 2:
                return "error: pemakaian find --size <min>..<max>"
            teks_min, teks_max = potongan[0], potongan[1]
        elif len(argumen) == 2: # bentuk <min> <max>
            teks_min, teks_max = argumen[0], argumen[1]
        else:
            return "error: pemakaian find --size <min>..<max> atau find --size <min> <max>"

        try:
            ukuran_min = int(teks_min)
            ukuran_max = int(teks_max)
        except ValueError:
            return "error: batas ukuran harus angka bulat"

        return self.fs.find(ukuran_min, ukuran_max)

    # mendeklarasikan fungsi run untuk mode interaktif (dipakai main.py)
    def run(self):
        print("Virtual File Explorer. Ketik 'help' untuk daftar perintah.")
        while True:
            try:
                baris = input("vfs%s> " % self.fs.cwd)
            except EOFError: # Ctrl+D atau akhir input
                print()
                break

            if baris.strip() == "exit" or baris.strip() == "quit":
                break

            keluaran = self.run_line(baris)
            if keluaran != "":
                print(keluaran)
