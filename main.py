import sys

from cli import CLI
from filesystem import FileSystem

# mendeklarasikan fungsi main sebagai titik masuk program
def main(argv=None):
    if argv is None:
        argv = sys.argv[1:]

    cli = CLI(buat_filesystem(argv))
    argv = sisa_argumen(argv)

    if len(argv) > 0:
        for baris in argv: # setiap argumen dijalankan sebagai satu perintah
            keluaran = cli.run_line(baris)
            if keluaran != "":
                print(keluaran)
        return 0

    if not sys.stdin.isatty(): # mode pipa, misalnya: echo "ls" | python main.py
        for baris in sys.stdin:
            if baris.strip() == "exit" or baris.strip() == "quit":
                break
            keluaran = cli.run_line(baris)
            if keluaran != "":
                print(keluaran)
        return 0

    cli.run()
    return 0


# mendeklarasikan fungsi buat_filesystem untuk membaca opsi --order sebelum perintah dijalankan
def buat_filesystem(argv):
    for i in range(len(argv) - 1):
        if argv[i] == "--order":
            try:
                return FileSystem(int(argv[i + 1]))
            except ValueError:
                return FileSystem()
    return FileSystem()


# mendeklarasikan fungsi sisa_argumen untuk membuang opsi --order dari daftar perintah
def sisa_argumen(argv):
    hasil = []
    i = 0
    while i < len(argv):
        if argv[i] == "--order":
            i += 2
            continue
        hasil.append(argv[i])
        i += 1
    return hasil


if __name__ == "__main__":
    sys.exit(main())
