import random
import time

from bst import BST
from btree import BTree

SEED = 42 # seed tetap supaya hasil eksperimen bisa diulang persis
JUMLAH_BST = 1000 # banyak nama pada eksperimen 1
JUMLAH_FILE = 10000 # banyak file pada eksperimen 2
ORDER_BTREE = [3, 16, 128] # order yang dibandingkan pada eksperimen 2
UKURAN_MAKS = 1000000 # batas atas ukuran file acak


# mendeklarasikan fungsi buat_nama untuk membuat daftar nama file yang sama pada kedua skenario
def buat_nama(jumlah):
    hasil = []
    for i in range(1, jumlah + 1):
        hasil.append("file%04d.txt" % i)
    return hasil


# mendeklarasikan fungsi ukur_bst untuk mengukur tinggi dan jumlah node dikunjungi pada satu skenario
def ukur_bst(nama_nama):
    bst = BST()

    mulai = time.perf_counter()
    for nama in nama_nama: # insert semua nama sesuai urutan yang diberikan
        bst.insert(nama, nama)
    waktu_insert = time.perf_counter() - mulai

    total_dikunjungi = 0
    maks_dikunjungi = 0

    mulai = time.perf_counter()
    for nama in nama_nama: # cari semua nama, catat node yang dikunjungi tiap pencarian
        bst.search(nama)
        total_dikunjungi += bst.last_visited
        if bst.last_visited > maks_dikunjungi:
            maks_dikunjungi = bst.last_visited
    waktu_cari = time.perf_counter() - mulai

    return (bst.height(), total_dikunjungi, maks_dikunjungi, waktu_insert, waktu_cari)


# mendeklarasikan fungsi ukur_btree untuk mengukur tinggi dan jumlah node dikunjungi B-Tree pada satu order
def ukur_btree(order, ukuran, nama_nama):
    btree = BTree(order)

    mulai = time.perf_counter()
    for i in range(len(nama_nama)): # key berbentuk (size, node_id)
        btree.insert((ukuran[i], i + 1), nama_nama[i])
    waktu_insert = time.perf_counter() - mulai

    jumlah_key = len(nama_nama)
    total_dikunjungi = 0

    mulai = time.perf_counter()
    for i in range(jumlah_key): # cari semua key, catat node B-Tree yang dikunjungi
        btree.search((ukuran[i], i + 1))
        total_dikunjungi += btree.last_visited
    waktu_cari = time.perf_counter() - mulai

    # range search dipakai untuk membuktikan indeks ukuran benar-benar mempercepat find
    batas_bawah = 400000
    batas_atas = 500000
    hasil_range = btree.range_search((batas_bawah, -1), (batas_atas, 2 ** 63))
    dikunjungi_range = btree.last_visited

    return (btree.height(), total_dikunjungi, dikunjungi_range, len(hasil_range), waktu_insert, waktu_cari)


# mendeklarasikan fungsi format_baris untuk menyusun satu baris tabel markdown
def format_baris(kolom):
    return "| " + " | ".join(kolom) + " |"


# mendeklarasikan fungsi cetak_tabel untuk mencetak header, pemisah, dan semua baris tabel
def cetak_tabel(judul_kolom, baris_baris):
    print(format_baris(judul_kolom))
    pemisah = []
    for i in range(len(judul_kolom)):
        if i == 0:
            pemisah.append("---")
        else:
            pemisah.append("---:")
    print(format_baris(pemisah))
    for baris in baris_baris:
        print(format_baris(baris))


# mendeklarasikan fungsi eksperimen_1 untuk membandingkan BST dengan nama terurut dan nama acak
def eksperimen_1():
    nama_terurut = buat_nama(JUMLAH_BST)

    nama_acak = list(nama_terurut) # salinan daftar, lalu diacak dengan seed tetap
    random.seed(SEED)
    random.shuffle(nama_acak)

    tinggi_terurut, total_terurut, maks_terurut, insert_terurut, cari_terurut = ukur_bst(nama_terurut)
    tinggi_acak, total_acak, maks_acak, insert_acak, cari_acak = ukur_bst(nama_acak)

    print("")
    print("## Eksperimen 1: BST dengan 1.000 nama (%d pencarian)" % JUMLAH_BST)
    print("")
    print("Seed pengacakan: %d. Tinggi = jumlah level BST, dihitung dengan height()." % SEED)

    baris = []
    baris.append([
        "Terurut (file0001, file0002, ...)",
        str(tinggi_terurut),
        str(total_terurut),
        "%.1f" % (total_terurut / JUMLAH_BST),
        str(maks_terurut),
        "%.4f" % insert_terurut,
        "%.4f" % cari_terurut,
    ])
    baris.append([
        "Acak (seed %d)" % SEED,
        str(tinggi_acak),
        str(total_acak),
        "%.1f" % (total_acak / JUMLAH_BST),
        str(maks_acak),
        "%.4f" % insert_acak,
        "%.4f" % cari_acak,
    ])
    cetak_tabel(
        ["Skenario", "Tinggi BST", "Total node dikunjungi", "Rata-rata per pencarian", "Maks per pencarian", "Waktu insert (s)", "Waktu 1.000 pencarian (s)"],
        baris,
    )


# mendeklarasikan fungsi eksperimen_2 untuk membandingkan B-Tree pada beberapa order
def eksperimen_2():
    nama_nama = []
    for i in range(JUMLAH_FILE):
        nama_nama.append("/data/file%05d.txt" % i)

    random.seed(SEED) # seed yang sama supaya ukuran file identik untuk semua order
    ukuran = []
    for i in range(JUMLAH_FILE):
        ukuran.append(random.randint(0, UKURAN_MAKS))

    baris = []
    for order in ORDER_BTREE:
        tinggi, total, dikunjungi_range, jumlah_range, insert, cari = ukur_btree(order, ukuran, nama_nama)
        baris.append([
            "Order %d" % order,
            str(tinggi),
            str(total),
            "%.2f" % (total / JUMLAH_FILE),
            str(dikunjungi_range),
            str(jumlah_range),
            "%.4f" % insert,
            "%.4f" % cari,
        ])

    print("")
    print("## Eksperimen 2: B-Tree dengan 10.000 file")
    print("")
    print("Ukuran file acak 0..%d byte (seed %d). Pencarian = 10.000 pencarian titik." % (UKURAN_MAKS, SEED))
    print("Range search = find ukuran 400.000..500.000 byte (inklusif).")

    cetak_tabel(
        ["Order B-Tree", "Tinggi", "Total node dikunjungi", "Rata-rata per pencarian", "Node dikunjungi pada range search", "Hasil range search", "Waktu insert (s)", "Waktu 10.000 pencarian (s)"],
        baris,
    )


# mendeklarasikan fungsi main sebagai titik masuk eksperimen
def main():
    print("# Hasil Eksperimen")
    print("")
    print("Dihasilkan oleh experiments.py. Angka pada laporan harus diambil dari output ini.")
    eksperimen_1()
    eksperimen_2()
    print("")


if __name__ == "__main__":
    main()
