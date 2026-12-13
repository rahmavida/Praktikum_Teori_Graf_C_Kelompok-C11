# Praktikum TG — The Knight's Tour dengan Pendekatan Graf

| | |
|---|---|
| **Mata Kuliah** | Teori Graf — Kelas C |
| **Tugas** | Tugas Praktikum (The Knight's Tour) |
| **Kelompok** | C11 |
| **Anggota** | 5025251148 Rahmavida Novita Setiani <br> 5025251139 Gita Aulia <br> 5025251095 Alessandro Almaz Filemon |

---

## 1. Latar Belakang Masalah

Sebuah bidak kuda diletakkan pada sebarang kotak papan catur **8 × 8**, lalu bergerak **dengan cara pergerakan kuda** (dua kotak lurus lalu satu kotak menyamping, berbentuk huruf "L") sampai mengunjungi **semua 64 kotak**. Setiap kotak harus dikunjungi **tepat satu kali**. Ada dua jenis penyelesaian:

1. **Open tour**: kuda boleh mengakhiri perjalanan di kotak mana saja.
2. **Closed tour**: kuda harus mengakhiri perjalanan pada *attacking square*, yaitu kotak yang bisa langsung diserang (dilompati) dari kotak awal, sehingga rute membentuk lingkaran tertutup.

Tugasnya adalah membuat program yang menyelesaikan kedua jenis tour tersebut dan **menunjukkan rute perjalanannya** secara bergambar.

[Rute closed tour 8 x 8] 

(<img width="775" height="560" alt="image" src="https://github.com/user-attachments/assets/37daa35b-8b28-4215-80b6-929d7e8e8982" />)

Gambar di atas adalah keluaran program untuk closed tour dari kotak `a8`. Titik hitam adalah kotak awal (hijau), garis hitam adalah lompatan kuda, panah menunjukkan lompatan terakhir, dan garis merah putus-putus adalah lompatan penutup kembali ke kotak awal. Angka kecil pada tiap kotak adalah urutan kunjungannya.

## 2. Penyelesaian

### 2.1 Pemodelan sebagai graf

Papan 8 × 8 dimodelkan sebagai graf sederhana *G*:

- **Simpul** adalah setiap kotak papan (ada 64 simpul).
- **Sisi** menghubungkan dua kotak jika kuda bisa melompat dari kotak yang satu ke kotak yang lain (selisih baris dan kolomnya `(1,2)` atau `(2,1)`).

Dengan pemodelan ini:

| Soal | Istilah dalam teori graf |
|---|---|
| Open tour | **Hamiltonian path** (jalur yang melewati semua simpul tepat sekali) |
| Closed tour | **Hamiltonian cycle** (siklus yang melewati semua simpul tepat sekali) |
| Derajat sebuah kotak | Banyak lompatan yang mungkin dari kotak itu (2 di sudut, maksimum 8 di tengah) |

Graf kuda bersifat **bipartit**: setiap lompatan selalu pindah warna kotak (hitam ↔ putih). Pada papan 8 × 8 jumlah kotak hitam dan putih sama (32 dan 32), sehingga siklus Hamilton (closed tour) mungkin ada. Pada open tour, kotak awal dan kotak akhir selalu berbeda warna.

### 2.2 Langkah algoritma

1. **`knight_graph`** membangun daftar ketetanggaan graf kuda.
2. **`_dfs_path`** mencari jalur Hamilton dengan DFS yang dipandu **aturan Warnsdorff**: dari kotak sekarang, kuda memilih kotak tujuan yang **derajat sisanya paling kecil** (paling sedikit tetangga yang belum dikunjungi), supaya kotak "sulit" dikunjungi lebih dulu dan tidak terisolasi. Dua hal tambahan:
   - **Pemutus seri acak** (dengan `seed` tetap, sehingga hasil bisa diulang).
   - **Pemangkasan**: jika ada kotak yang belum dikunjungi tetapi tidak punya tetangga sisa (kecuali memang kotak terakhir), cabang itu langsung dibuang dan DFS mundur (*backtracking*).
3. Jika satu percobaan melewati batas simpul (`ATTEMPT_BUDGET`), program mengulang dengan pemutus seri acak yang baru.
4. **Closed tour**: dari jalur Hamilton yang ditemukan, **`_close_path`** memakai **rotasi Posa**. Jika ujung jalur `v_akhir` bertetangga dengan simpul `v_i`, ekor jalur dibalik sehingga ujung jalur berganti menjadi `v_(i+1)`. Rotasi diulang sampai ujung jalur menempel ke kotak awal, lalu jalur menjadi siklus. Kotak awal tidak pernah berpindah.
5. **`verify_tour`** memeriksa hasil secara mandiri: semua 64 kotak terkunjungi tepat sekali, setiap lompatan adalah gerakan kuda, dan (untuk closed tour) kotak akhir menyerang kotak awal. Status ini ditampilkan pada output.

### 2.3 Kompleksitas

- Membangun graf: konstan untuk papan 8 × 8 (64 simpul, paling banyak 8 sisi per simpul).
- Secara umum, mencari Hamiltonian path adalah masalah NP-complete sehingga DFS dengan *backtracking* bisa eksponensial pada kasus terburuk. Karena itu program membatasi simpul per percobaan, jumlah percobaan, dan jumlah rotasi Posa (lihat bagian 4).
- Pada praktiknya aturan Warnsdorff membuat tour ditemukan hampir seketika: semua 64 kotak awal, baik open maupun closed, selesai kurang dari 0,1 detik.

## 3. Fitur Program

- **Open tour dan closed tour** dalam satu program, pada papan **8 × 8**.
- **Kotak awal bebas** (a1 sampai h8): ketik notasi catur (`a8`) atau `baris,kolom` (`1,1` = kiri-atas), plus tombol **Kotak awal acak**.
- **Papan catur mini yang bisa diklik** pada kotak INPUT (label a–h dan 1–8): klik sebuah kotak untuk memilihnya sebagai kotak awal, kotak terpilih ditandai hijau dengan ikon kuda ♞, dan tour langsung diproses.
- **Rute bergambar**: jendela popup dengan papan, nomor langkah, garis rute, titik awal, panah akhir, dan garis merah putus-putus untuk lompatan penutup closed tour.
- **Animasi langkah demi langkah** (tombol Animasi, slider langkah, pengatur kecepatan, ikon kuda ♞ bergerak). Nomor langkah bisa dihidupkan/dimatikan.
- **Output teks**: urutan kunjungan dalam notasi catur dan **papan bernomor** (angka = urutan kunjungan).
- **Verifikasi otomatis** hasil tour pada setiap output.
- **Simpan gambar** sebagai `.svg` dan **simpan hasil** sebagai `.txt`.
- **Antarmuka GUI** (Tkinter) dengan kotak **INPUT** dan **OUTPUT** yang dipisahkan jelas, serta **mode terminal** untuk yang lebih suka command line.
- **Uji semua kotak awal** (`--all-starts`) untuk membuktikan tour ditemukan dari setiap kotak.
- **Variasi rute** dengan opsi `--seed`.
- **Validasi input**: kotak awal di luar papan atau format salah menghasilkan pesan kesalahan, bukan program berhenti.

## 4. Batasan Program

| Konstanta (bagian atas `knight_tour.py`) | Nilai | Fungsi |
|---|---|---|
| `N` | 8 | Ukuran papan, tetap 8 × 8 sesuai soal. |
| `ATTEMPT_BUDGET` | 20.000 | Batas simpul DFS dalam satu percobaan sebelum diulang dengan pemutus seri acak baru. |
| `MAX_ATTEMPTS` | 3.000 | Batas percobaan ulang. Jika terlampaui, muncul pesan kesalahan (`NoTour`). |
| `POSA_LIMIT` | 300.000 | Batas rotasi untuk menutup jalur menjadi siklus. |

Beberapa hal yang perlu diketahui:

- Rute yang ditemukan **bukan satu-satunya**. Jumlah tour pada papan 8 × 8 sangat banyak. Opsi `--seed` menghasilkan rute lain, dan dengan seed yang sama hasilnya selalu sama.
- Ukuran papan sengaja dikunci 8 × 8 sesuai soal, sehingga tidak ada pengaturan ukuran lain.

## 5. Cara Menjalankan

**Prasyarat:** Python 3.8 atau lebih baru. Tidak ada library tambahan. Tkinter sudah termasuk pada instalasi Python standar di Windows dan macOS.

```bash
git clone https://github.com/rahmavida/Praktikum_Teori_Graf_C_Kelompok-C11.git
cd ppt_02
```

**Mode GUI** (default):

```bash
python knight_tour.py
```

atau

```bash
py knight_tour.py
```

1. Tentukan **Kotak awal** dengan mengetik (contoh `a8`) atau dengan **mengklik kotak pada papan mini**. Pilih **Open tour** atau **Closed tour**.
2. Klik **Proses** (atau tekan Enter).
3. Hasil muncul pada kotak **OUTPUT**. Klik **Tampilkan rute tour** untuk melihat gambar dan animasinya, dan **Simpan gambar** untuk menyimpannya.

**Mode terminal:**

```bash
python knight_tour.py --cli                          # input diketik saat diminta
python knight_tour.py --start a8                     # open tour
python knight_tour.py --start a8 --closed            # closed tour
python knight_tour.py --start d4 --out tour.svg      # simpan gambar
python knight_tour.py --start a8 --seed 3            # rute lain
python knight_tour.py --closed --all-starts          # uji semua 64 kotak awal
```

[Tampilan GUI] 

(<img width="685" height="649" alt="image" src="https://github.com/user-attachments/assets/28dfcca2-922e-47a6-9cdc-bca972058ec0" />)

[Tampilan rute open tour] 

(<img width="692" height="655" alt="image" src="https://github.com/user-attachments/assets/1634a99f-9fca-47f8-bb6d-5a3ccc1b0e77" />)

[Tampilan rute closed tour]

(<img width="688" height="650" alt="image" src="https://github.com/user-attachments/assets/745c5b89-6dcf-4d4c-8628-38c4a0247894" />)

## 6. Struktur Kode

| Bagian pada `knight_tour.py` | Isi |
|---|---|
| Algoritma | `knight_graph`, `_dfs_path`, `_close_path`, `solve`, `verify_tour` |
| Input | `parse_square` |
| Visualisasi | `build_scene`, `draw_on_canvas`, `scene_to_svg` (tanpa library tambahan) |
| Output teks | `order_board_text`, `moves_text`, `result_sections`, `format_result` |
| Antarmuka | `run_cli` (terminal) dan `run_gui` (Tkinter, termasuk papan mini `draw_board` dan `on_board_click`) |

## 7. Hasil Uji

Seluruh hasil di bawah disalin dari keluaran program (`seed` bawaan = 0).

**Uji tour tunggal**

| No | Kotak awal | Jenis | Kotak akhir | Lompatan | Verifikasi | Keterangan |
|---|---|---|---|---|---|---|
| 1 | `a8` | Open | `e7` | 63 | Valid | Soal utama, kuda di kiri-atas seperti pada slide |
| 2 | `a8` | Closed | `b6` | 64 | Valid | `b6` menyerang `a8` |
| 3 | `d4` | Open | `c4` | 63 | Valid | Kotak awal di tengah papan |
| 4 | `d4` | Closed | `f3` | 64 | Valid | `f3` menyerang `d4` |
| 5 | `h1` | Open | `a7` | 63 | Valid | Kotak awal di sudut kanan-bawah |
| 6 | `h1` | Closed | `g3` | 64 | Valid | `g3` menyerang `h1` |
| 7 | `f7` | Open | `e3` | 63 | Valid | Kotak awal di dekat sudut |

Papan bernomor untuk kasus no. 2 (closed tour dari `a8`):

```
    a  b  c  d  e  f  g  h
8 | 1 22 41 52  3 24  5 50
7 |42 53  2 23  6 51 32 25
6 |21 64 55 40 33  4 49  8
5 |54 43 38 63 56  7 26 31
4 |61 20 57 44 39 34  9 48
3 |14 17 62 37 58 47 30 27
2 |19 60 15 12 45 28 35 10
1 |16 13 18 59 36 11 46 29
```

**Uji semua kotak awal** (`--all-starts`)

| No | Jenis | Seed | Berhasil | Keterangan |
|---|---|---|---|---|
| 8 | Open | 0 | 64 dari 64 | Tour ditemukan dari setiap kotak |
| 9 | Closed | 0 | 64 dari 64 | Siklus bisa dimulai dari kotak mana pun |
| 10 | Closed | 1, 2, 3, 4 | 64 dari 64 (tiap seed) | Hasil konsisten pada seed lain |

**Uji masukan yang ditolak** (program menampilkan pesan kesalahan, tidak berhenti mendadak)

| No | Input kotak awal | Hasil |
|---|---|---|
| 11 | `z9` | Ditolak: kotak di luar papan 8 × 8 |
| 12 | `i1` | Ditolak: kotak di luar papan 8 × 8 |
| 13 | `9,9` | Ditolak: kotak di luar papan 8 × 8 |
| 14 | `a0` | Ditolak: kotak di luar papan 8 × 8 |
| 15 | `xyz` | Ditolak: format tidak valid |
