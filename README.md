# 🍒 Syila Buah - Aplikasi Kasir Desktop POS

Aplikasi kasir desktop modern (Point of Sale) khusus untuk toko buah **Syila Buah**. Dibuat menggunakan Python dengan antarmuka grafis (GUI) modern berbasis **CustomTkinter** dan penyimpanan database lokal **SQLite**.

---

## 🌟 Fitur Utama

1. **🛒 POS (Point of Sale) Transaksi Kasir**
   - Pencarian produk buah secara real-time.
   - Pilihan tipe pelanggan: **Biasa (diskon 2% per kelipatan Rp 100.000 belanja)** dan **Member**.
   - Otomatis menghitung subtotal, diskon belanja, biaya kirim, total net belanja, dan uang kembalian secara real-time.

2. **💎 Sistem Poin & Keanggotaan Member**
   - Dapatkan **1 poin** setiap kelipatan belanja **Rp 20.000**.
   - Potongan harga otomatis **diskon 1% untuk setiap 2 poin** (kelipatan penggunaan 2 poin).
   - Akumulasi sisa poin tetap tersimpan dan tidak di-reset total saat checkout.
   - Deteksi kartu member tidak aktif secara otomatis jika member tidak belanja lebih dari **2 bulan**.

3. **🖨️ Cetak Struk Belanja Instan**
   - Pop-up struk nota belanja otomatis tampil setelah transaksi sukses diproses.
   - Tombol **Cetak Struk** untuk mencetak langsung ke printer bawaan Windows.
   - Teks struk cadangan otomatis muncul jika printer tidak terdeteksi.

4. **📦 Kelola Stok Buah & Produk**
   - Operasi CRUD (Tambah, Edit, Hapus) data produk buah.
   - Fitur pengurutan daftar buah berdasarkan **ID Produk** atau **Jumlah Stok**.

5. **👥 Kelola User & Member**
   - CRUD akun kasir dan pendaftaran member baru.
   - Pendaftaran member dikenakan biaya registrasi Rp 10.000 yang otomatis tercatat dalam laporan keuangan toko.

6. **📊 Laporan Bisnis Gabungan Terpadu**
   - **Tab Laporan Transaksi**: Melihat riwayat penjualan kasir lengkap dengan fitur **Retur Transaksi** (pembatalan transaksi, input alasan retur, refund uang, dan otomatis mengembalikan jumlah stok ke database).
   - **Tab Laporan Stok**: Menampilkan log historis pergerakan stok masuk dan keluar secara rinci.
   - **Tab Laporan Member**: Menampilkan total pendapatan registrasi member baru, daftar member baru, serta statistik belanja member aktif bulan ini.
   - Tombol cetak laporan operasional serta kirim ringkasan laporan ke nomor WhatsApp Owner.

7. **👁️ Tampilkan/Intip Password**
   - Ditambahkan tombol mata (**👁** / **🔒**) di halaman login utama serta dialog pendaftaran user baru untuk mempermudah kasir memverifikasi password sebelum disimpan.

---

## 🛠️ Persyaratan Sistem

- **Python 3.10** ke atas.
- Database **SQLite** (sudah terintegrasi secara bawaan).

---

## 🚀 Cara Instalasi & Menjalankan Aplikasi

1. **Clone Repository ini**
   ```bash
   git clone https://github.com/USERNAME/syila_gui.git
   cd syila_gui
   ```

2. **Install Dependensi Library yang Dibutuhkan**
   Aplikasi ini menggunakan library **CustomTkinter** untuk antarmuka GUI yang modern.
   ```bash
   pip install customtkinter
   ```

3. **Jalankan Aplikasi**
   Jalankan file utama `main.py` menggunakan python:
   ```bash
   python main.py
   ```

4. **Informasi Akun Default (Login Uji Coba)**
   - **Akun Kasir**:
     - Email: `kasir@syila.com`
     - Password: `kasir123`

---

## 📸 Tangkapan Layar (Screenshot GUI)

Berikut adalah beberapa tampilan antarmuka dari aplikasi kasir **Syila Buah**:

| Halaman Login | Antarmuka Kasir (POS) |
| :---: | :---: |
| ![Tampilan Login](assets/login.png) | ![Tampilan POS Kasir](assets/pos.png) |

| Kelola Stok Buah | Laporan Bisnis & Retur |
| :---: | :---: |
| ![Kelola Stok](assets/stok.png) | ![Laporan & Retur](assets/laporan.png) |

> **Catatan**:  file screenshot aplikasi ini di dalam folder `assets/` dengan nama file `login.png`, `pos.png`, `stok.png`, dan `laporan.png`

