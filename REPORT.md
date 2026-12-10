# Laporan Eksperimen

Semua angka di laporan ini diambil dari satu kali run `python experiments.py` (seed 42). Script berjalan di Python 3.11.9, Windows. Karena seed tetap, perbandingan antar skenario memakai data yang sama. Waktu dalam detik dinding (wall clock) dan bisa berubah sedikit antar run.

## Eksperimen 1: BST dengan 1.000 nama

1000 nama `file0001.txt` sampai `file1000.txt` dimasukkan ke BST kosong. Skenario pertama memasukkan nama sesuai urutan abjad. Skenario kedua memasukkan nama yang sama setelah diacak dengan `random.seed(42)`. Setelah itu setiap nama dicari satu kali dan BST mencatat jumlah node yang dikunjungi.

| Skenario | Tinggi BST | Total node dikunjungi | Rata-rata per pencarian | Maks per pencarian | Waktu insert (s) | Waktu 1.000 pencarian (s) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Terurut (file0001, file0002, ...) | 1000 | 500500 | 500.5 | 1000 | 0.0989 | 0.1054 |
| Acak (seed 42) | 21 | 12151 | 12.2 | 21 | 0.0029 | 0.0035 |

### Pembahasan

**BST terurut menjadi rantai.** Nama yang masuk berurutan abjad selalu lebih besar dari node terakhir. Karena itu setiap insert berjalan ke anak kanan saja, dan BST tidak bercabang sama sekali. Bentuknya menjadi rantai (linked list) dengan tinggi 1000, yaitu satu simpul per nama. Tinggi BST minimum untuk 1000 node adalah sekitar 10, jadi skenario terurut 100 kali lebih tinggi.

**Jumlah kunjungan 500500 bukan angka acak.** Untuk rantai, pencarian nama ke-i mengunjungi i simpul. Totalnya 1 + 2 + ... + 1000 = 1000 * 1001 / 2 = 500500. Rata-rata 500,5 kunjungan per pencarian berarti pencarian berjalan linear, O(n), bukan O(log n). Pencarian nama terakhir mengunjungi 1000 simpul, dan itulah nilai maksimum pada tabel.

**BST acak tetap sehat.** Dengan urutan acak, tinggi BST 21. Batas teoretis untuk 1000 node acak adalah sekitar 2 * log2(1000) = 20, jadi hasil ini wajar. Rata-rata kunjungan 12,2 per pencarian mendekati log2(1000) = 10, dan maksimum 21 sama dengan tinggi pohon. Ini menunjukkan BST bekerja seperti yang diharapkan pada data acak.

**Waktu sejalan dengan jumlah kunjungan.** Insert terurut butuh 0,0989 s, insert acak 0,0029 s, atau sekitar 34 kali lebih lambat karena setiap insert menelusuri seluruh rantai. Pencarian juga 0,1054 s berbanding 0,0035 s, sekitar 30 kali lebih lambat. Perbedaan ini muncul dari bentuk pohon, bukan dari biaya insert per simpul.

**Kesimpulan.** BST tanpa penyeimbang tidak cocok untuk nama yang masuk berurutan, misalnya nama file bernomor. Untuk itu program memakai B-Tree sebagai indeks ukuran dan hash table untuk pencarian path. BST tetap dipakai untuk `ls` per folder, karena jumlah isi satu folder biasanya kecil.

## Eksperimen 2: B-Tree dengan 10.000 file

10.000 file `/data/file00000.txt` sampai `/data/file09999.txt` diberi ukuran acak 0..1.000.000 byte (seed 42, ukuran sama untuk ketiga order). Key yang dimasukkan berbentuk `(size, node_id)` supaya unik. Setiap order diuji tiga hal: 10.000 pencarian titik, satu range search ukuran 400.000..500.000 byte (inklusif, sama dengan `find --size 400000..500000`), dan waktu insert.

| Order B-Tree | Tinggi | Total node dikunjungi | Rata-rata per pencarian | Node dikunjungi pada range search | Hasil range search | Waktu insert (s) | Waktu 10.000 pencarian (s) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Order 3 | 10 | 94337 | 9.43 | 580 | 1002 | 0.1412 | 0.1600 |
| Order 16 | 4 | 39075 | 3.91 | 95 | 1002 | 0.1156 | 0.0925 |
| Order 128 | 2 | 19890 | 1.99 | 13 | 1002 | 0.2155 | 0.2273 |

Catatan: pada program, `order` adalah kapasitas maksimum key dalam satu node, jadi order 16 berarti satu node memuat sampai 16 key.

### Pembahasan

**Tinggi turun saat order naik.** Order 3 menghasilkan tinggi 10, order 16 tinggi 4, dan order 128 hanya tinggi 2. Pohon yang lebih pendek berarti lebih sedikit lompatan antar node. Rata-rata node dikunjungi ikut turun: 9,43, lalu 3,91, lalu 1,99 per pencarian. Hasil pencarian tetap sama untuk ketiga order, yaitu 1002 file pada rentang ukuran itu.

**Order 128 lebih lambat walaupun pohonnya paling pendek.** Waktu 10.000 pencarian naik dari 0,0925 s (order 16) menjadi 0,2273 s (order 128), sekitar 2,5 kali lebih lambat. Waktu insert juga naik, 0,1156 s menjadi 0,2155 s. Penyebabnya adalah pencarian di dalam node. Program mencari key dalam satu node dengan scan linear, karena aturan tugas melarang `bisect`. Node order 128 menyimpan sampai 128 key, jadi satu kunjungan node bisa berarti memeriksa sampai 128 key. Pada order 16 satu node hanya memuat 16 key. Jumlah node yang dikunjungi lebih sedikit, tetapi kerja per node jauh lebih besar. Karena itu total waktu bisa lebih buruk.

**Order 16 menjadi pilihan terbaik pada data ini.** Order 16 memberi rata-rata 3,91 node per pencarian dan waktu tercepat untuk insert maupun pencarian. Pohonnya cukup rendah, tetapi node masih cukup kecil untuk discan cepat. Order 3 tinggi dan terlalu banyak lompatan node. Order 128 terlalu lebar untuk scan linear.

**Range search paling terbantu oleh order besar.** Untuk rentang 400.000..500.000 byte, order 3 mengunjungi 580 node, order 16 mengunjungi 95 node, dan order 128 hanya 13 node. Hasilnya tetap 1002 file. Ini menunjukkan indeks ukuran pada B-Tree mempercepat `find --size`: program tidak perlu memeriksa 10.000 file satu per satu, tetapi range search tetap butuh waktu lebih besar pada node lebar karena scan linear yang sama.

**Kesimpulan.** B-Tree jauh lebih stabil daripada BST untuk data yang masuk berurutan. Semua order memberi tinggi dan jumlah kunjungan yang kecil. Order besar menurunkan tinggi tetapi menaikkan biaya per node. Pada implementasi ini, order 16 adalah kompromi terbaik, dan order besar hanya unggul kalau isi node bisa dicari dengan binary search.

## Ringkasan Perbandingan

| Hal | BST terurut | BST acak | B-Tree order 16 |
| --- | ---: | ---: | ---: |
| Tinggi | 1000 | 21 | 4 |
| Rata-rata node per pencarian | 500.5 | 12.2 | 3.91 |
| Sifat pertumbuhan | O(n) | O(log n) | O(log n) |

Dari ketiga skenario, BST pada data terurut adalah satu-satunya yang gagal menjaga tinggi logaritmik. Itu alasan program tidak memakai BST untuk indeks ukuran, dan menggantinya dengan B-Tree.
