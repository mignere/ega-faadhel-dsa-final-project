# dsa-final-project
Ega's and Faadhel's DSA Final Project Repository.

Repository: https://github.com/mignere/ega-faadhel-dsa-final-project

## MEMBERS OF THIS PROJECT
1. Mukgot Ega Sahputra | 1519625002
2. Faadhel Mubaarak | 1519625012

## DESKRIPSI
CLI Virtual File Explorer. Program menyimpan file, folder, dan symlink di memori, lalu memakai empat struktur data buatan sendiri: hash table (path → node), BST per folder, B-Tree (indeks ukuran), dan graph berarah (containment + symlink).

## CARA MENJALANKAN
Butuh Python 3 (dites pada Python 3.11.9). Tidak ada dependensi untuk program utama.

Mode interaktif:
```
python main.py
```

Satu atau beberapa perintah langsung dari argumen:
```
python main.py "mkdir /docs" "touch /docs/a.txt --size 120" "tree /" "find --size 0..500"
```

Perintah dari pipa:
```
echo "ls /" | python main.py
```

Mode interaktif memakai prompt `vfs<folder>`. Ketik `help` untuk bantuan dan `exit` untuk keluar.

## DAFTAR PERINTAH
| Perintah | Keterangan |
| --- | --- |
| `mkdir <path>` | Membuat folder baru. Folder induk harus sudah ada. |
| `touch <nama> --size <n>` | Membuat file berukuran `n` byte (0..). |
| `cd <path>` | Pindah folder. Mendukung path absolut, relatif, `.`, dan `..`. |
| `ls [path]` | Menampilkan isi folder, terurut sesuai inorder BST. Folder diberi tanda `/`, link ditulis `nama -> target`. |
| `stat <path>` | Menampilkan path, tipe, ukuran, id, dan untuk link: target serta status `ok` atau `broken`. |
| `ln <target> <nama>` | Membuat symlink ke target yang sudah ada. |
| `tree [path] [--follow-links]` | Menampilkan struktur folder. Siklus symlink ditandai `[cycle]`, target hilang ditandai `[broken]`. |
| `find --size <min>..<max>` | Mencari file pada rentang ukuran, batas ikut dihitung (inklusif). |
| `find --size <min> <max>` | Bentuk lain dari perintah yang sama. |
| `rm <path>` | Menghapus file atau link dan memperbarui semua indeks. Folder dan root ditolak. |
| `help` | Menampilkan daftar perintah. |
| `exit` | Keluar dari mode interaktif. |

Contoh sesi:
```
python main.py "mkdir /docs" "touch /docs/a.txt --size 120" "touch /docs/b.txt --size 900" "ln /docs/a.txt /docs/link_a" "tree /docs" "find --size 100..1000" "rm /docs/a.txt" "stat /docs/link_a"
```

Contoh keluaran:
```
/docs/
  - a.txt (120 B)
  - b.txt (900 B)
  - link_a -> /docs/a.txt
```

## CARA MENJALANKAN TEST
Pasang pytest sekali saja:
```
python -m pip install pytest
```

Jalankan semua test:
```
python -m pytest -q
```

Test berisi test bawaan `bst.py`/`hash_table.py`, test regresi bug yang sudah diperbaiki, test `btree.py` dan `graph.py`, serta test integrasi perintah `filesystem.py`, `cli.py`, dan `main.py`.

## BATASAN YANG DIKETAHUI
- **BST per folder melambat pada ribuan nama berurutan.** Nama yang masuk berurutan membuat BST menjadi rantai, jadi pencarian berjalan linear. Pada 10.000 file dalam satu folder, insert berurutan butuh sekitar 18 detik (18,33 s pada pengukuran terakhir). Indeks ukuran memakai B-Tree, bukan BST, supaya `find` tetap cepat.
- **`cd` ke symlink ditolak.** Perintah `cd` hanya menerima folder asli. Link ke folder menjawab `error: ... adalah link, bukan folder`, supaya jalur kerja tidak berubah tanpa disadari.
- **Nama berspasi tidak didukung.** Perintah dipisah menurut spasi, jadi nama seperti `my file.txt` tidak bisa dipakai. Gunakan nama tanpa spasi.
- **Link ke link tidak diikuti `tree`.** `tree --follow-links` mengikuti satu tingkat link saja. Link yang targetnya link lain hanya ditampilkan sebagai teks, dan siklus lewat folder induk ditandai `[cycle]`.
