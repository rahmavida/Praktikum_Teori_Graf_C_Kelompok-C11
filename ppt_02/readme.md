# Praktikum TG02 — Largest Monotonically Increasing Subsequence dengan Tree

| | |
|---|---|
| **Mata Kuliah** | Teori Graf — Kelas C |
| **Tugas** | Tugas Praktikum 1 (TG02 – Tree) |
| **Kelompok** | C11 |
| **Anggota** | 5025251148 Rahmavida Novita Setiani <br> 5025251139 Gita Aulia <br> 5025251095 Alessandro Almaz Filemon |

---

## 1. Latar Belakang Masalah

Diberikan sebuah deret bilangan. *Largest Monotonically Increasing Subsequence* (LIS) adalah rangkaian bilangan **terpanjang** yang bisa dipilih dari deret tersebut dengan aturan:

1. **Urutan posisi dipertahankan.** Bilangan yang dipilih harus muncul dalam urutan yang sama seperti di deret asli, tetapi tidak harus bersebelahan (boleh melompati bilangan lain).
2. **Nilainya naik.** Setiap bilangan terpilih harus lebih besar daripada bilangan terpilih sebelumnya.

![contoh gambar tree](img/image.png)

Contoh pada gambar diatas memakai deret `4, 1, 13, 7, 0, 2, 8, 11, 3`. Salah satu subsequence naik yang bisa dibentuk adalah `1, 7, 8, 11`: angka 7 berada di sebelah kanan 1 dan lebih besar dari 1, angka 8 berada di sebelah kanan 7 dan lebih besar dari 7, begitu seterusnya. Tugas nya adalah menemukan subsequence naik **yang paling panjang** memakai pendekatan tree.


## 2. Penyelesaian

### 2.1 Cara membangun tree

Deret input diubah menjadi sebuah tree dengan aturan berikut:

- **Root** adalah node kosong (tidak mewakili angka apa pun).
- **Anak dari root** adalah *seluruh* angka pada deret, karena setiap angka berpotensi menjadi awal sebuah subsequence.
- **Anak dari sebuah node** (misal angka pada posisi ke-*i*) adalah setiap angka pada posisi ke-*j* dengan *j > i* dan nilainya lebih besar dari angka node tersebut.

Dengan aturan ini, setiap jalur dari root ke sebuah node merupakan satu subsequence naik yang valid. Maka subsequence naik **terpanjang** adalah jalur root–leaf yang **paling dalam**.

Contoh untuk deret `1 3 2 4` (tanda `*` menandai node yang berada di jalur LIS):

```
root
|-- 1 *
|   |-- 3 *
|   |   `-- 4 *
|   |-- 2 *
|   |   `-- 4 *
|   `-- 4
|-- 3
|   `-- 4
|-- 2
|   `-- 4
`-- 4
```

### 2.2 Langkah algoritma

1. **`build_tree`** membangun tree secara rekursif. Setelah anak-anak sebuah node selesai dibangun, program menyimpan atribut `height` pada node tersebut, yaitu banyaknya node pada jalur terpanjang ke bawah (termasuk node itu sendiri).
2. Panjang LIS = `height` dari root dikurangi 1 (root tidak dihitung).
3. **`longest_paths`** menelusuri tree dari root dan hanya mengikuti anak yang `height`-nya tepat satu lebih kecil dari induknya. Setiap jalur yang berakhir di leaf pada penelusuran ini adalah satu LIS. Dengan cara ini **semua** LIS yang panjangnya sama ikut terkumpul, tidak hanya satu.
4. Node dan sisi yang dilalui penelusuran tadi ditandai, lalu dipakai untuk memberi warna merah pada gambar tree dan tanda `*` pada tree versi teks.

### 2.3 Kompleksitas

Pada kasus terburuk (deret yang naik seluruhnya, misal `1 2 3 ... n`), setiap himpunan bagian dari deret menjadi satu jalur, sehingga jumlah node tree mencapai **2ⁿ**. Waktu dan memori yang dibutuhkan ikut tumbuh eksponensial. Karena itu program memberi batas (lihat bagian 4).

## 3. Fitur Program

- **Dua cara input**: ketik manual pada kolom input, atau muat dari file `.txt`.
- **Menampilkan semua LIS** dengan panjang maksimum, bukan hanya satu.
- **Tree versi teks** pada kotak output, dengan tanda `*` pada node di jalur LIS.
- **Gambar tree**: jendela popup yang bisa di-scroll, jalur LIS berwarna merah. Gambar dapat disimpan sebagai file `.svg`.
- **Antarmuka GUI** (Tkinter) dengan kotak **INPUT** dan **OUTPUT** yang dipisahkan jelas, serta **mode terminal** untuk yang lebih suka command line.
- **Pilihan aturan naik**: naik tegas (`<`, default) atau naik tidak turun (`<=`, nilai yang sama boleh).
- **Validasi input**: input yang bukan angka menghasilkan pesan kesalahan, bukan program berhenti.

## 4. Batasan Program

| Konstanta (bagian atas `lis_tree.py`) | Nilai | Fungsi |
|---|---|---|
| `MAX_NODES` | 200.000 | Jika tree melebihi jumlah ini, proses dihentikan dengan pesan kesalahan (`TreeTooLarge`). |
| `DRAW_LIMIT` | 1.500 | Jika tree melebihi jumlah node ini, gambar tidak dibuat (hasil teks tetap ditampilkan). |

Kedua nilai bisa diubah sesuai kemampuan komputer. Sebagai gambaran, deret `1 2 3 ... 10` menghasilkan 1.024 node (masih digambar), `1 2 ... 11` menghasilkan 2.048 node (tidak digambar), dan `1 2 ... 25` ditolak karena melewati `MAX_NODES`.

Jika ada beberapa angka yang sama pada deret, LIS dibedakan berdasarkan **posisi** angkanya. Akibatnya dua jalur dengan isi yang sama tetapi berasal dari posisi berbeda akan dihitung sebagai dua LIS (lihat kasus uji no. 5).

## 5. Cara Menjalankan

**Prasyarat:** Python 3.8 atau lebih baru. Tidak ada library tambahan. Tkinter sudah termasuk pada instalasi Python standar di Windows dan macOS.

```bash
git clone https://github.com/rahmavida/Praktikum_Teori_Graf_C_Kelompok-C11.git
cd ppt_02
```

**Mode GUI** (default):

```bash
python lis_tree.py
```

atau

```bash
py lis_tree.py
```

1. Isi kolom pada kotak **INPUT** dengan deret angka yang dipisahkan spasi, atau klik **Muat dari file**.
2. Klik **Proses** (atau tekan Enter).
3. Hasil muncul pada kotak **OUTPUT**. Klik **Tampilkan gambar tree** untuk melihat gambarnya, dan **Simpan gambar** untuk menyimpannya.

**Mode terminal:**

```bash
python lis_tree.py --cli                          # input diketik saat diminta
python lis_tree.py --input "4 1 13 7 0 2 8 11 3"  # input lewat argumen
python lis_tree.py --file angka.txt               # input dari file
python lis_tree.py --input "1 2 2 3" --non-strict # nilai sama diperbolehkan
python lis_tree.py --input "4 1 13 7" --out tree.svg  # simpan gambar
```

![Tampilan GUI](img/gui.png)
![Tampilan Tree](img/tree.png)

## 6. Struktur Kode

| Bagian pada `lis_tree.py` | Isi |
|---|---|
| Algoritma | `Node`, `build_tree`, `longest_paths`, `solve` |
| Input | `parse_numbers`, `read_file` |
| Visualisasi | `build_scene`, `draw_on_canvas`, `scene_to_svg` (tanpa library tambahan) |
| Output teks | `tree_to_text`, `result_sections`, `format_result` |
| Antarmuka | `run_cli` (terminal) dan `run_gui` (Tkinter) |

## 7. Hasil Uji

Seluruh hasil di bawah disalin dari keluaran program.

| No | Input | Aturan | Panjang LIS | Banyak LIS | Isi LIS | Keterangan |
|---|---|---|---|---|---|---|
| 1 | `4 1 13 7 0 2 8 11 3` | `<` | 4 | 4 | `[4, 7, 8, 11]`<br>`[1, 7, 8, 11]`<br>`[1, 2, 8, 11]`<br>`[0, 2, 8, 11]` | Contoh slide TG02 halaman 3 (tree 49 node, sama dengan gambar di slide) |
| 2 | `5 4 3 2 1` | `<` | 1 | 5 | `[5]` `[4]` `[3]` `[2]` `[1]` | Deret menurun, tidak ada pasangan yang naik |
| 3 | `1 3 2 4` | `<` | 3 | 2 | `[1, 3, 4]`<br>`[1, 2, 4]` | Dua jalur dengan panjang sama |
| 4 | `7` | `<` | 1 | 1 | `[7]` | Deret satu elemen |
| 5 | `1 2 2 3` | `<` | 3 | 2 | `[1, 2, 3]`<br>`[1, 2, 3]` | Angka kembar: isi sama tetapi dari posisi berbeda, dihitung dua |
| 6 | `1 2 2 3` | `<=` | 4 | 1 | `[1, 2, 2, 3]` | Nilai sama diperbolehkan |
| 7 | `3.5 1 2.5 4` | `<` | 3 | 1 | `[1, 2.5, 4]` | Input bilangan desimal |
| 8 | `1 2 3 4 5 6 7 8 9 10` | `<` | 10 | 1 | `[1, 2, 3, 4, 5, 6, 7, 8, 9, 10]` | Tree 1.024 node, masih bisa digambar |
| 9 | `1 2 3 4 5 6 7 8 9 10 11` | `<` | 11 | 1 | `[1, 2, ..., 11]` | Tree 2.048 node, melewati `DRAW_LIMIT`: hasil teks tampil, gambar tidak dibuat |
| 10 | `1 2 3 ... 25` | `<` | – | – | – | Melewati `MAX_NODES`: program menampilkan pesan kesalahan |
| 11 | `abc` | `<` | – | – | – | Bukan angka: program menampilkan pesan kesalahan |