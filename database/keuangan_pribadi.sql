-- =========================================================
-- Database: keuangan_pribadi
-- Modul 5 — Database Design
-- Aplikasi Pencatatan Keuangan Pribadi
-- =========================================================

CREATE DATABASE IF NOT EXISTS keuangan_pribadi
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE keuangan_pribadi;

-- ---------------------------------------------------------
-- Tabel: pengguna
-- ---------------------------------------------------------
CREATE TABLE pengguna (
  id_pengguna INT AUTO_INCREMENT PRIMARY KEY,
  nama        VARCHAR(100) NOT NULL,
  email       VARCHAR(100) NOT NULL UNIQUE,
  password    VARCHAR(255) NOT NULL,
  created_at  TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- ---------------------------------------------------------
-- Tabel: orang_tua
-- ---------------------------------------------------------
CREATE TABLE orang_tua (
  id_orang_tua INT AUTO_INCREMENT PRIMARY KEY,
  id_pengguna  INT NOT NULL,
  nama         VARCHAR(100) NOT NULL,
  email        VARCHAR(100) NOT NULL UNIQUE,
  password     VARCHAR(255) NOT NULL,
  CONSTRAINT fk_orangtua_pengguna FOREIGN KEY (id_pengguna)
    REFERENCES pengguna(id_pengguna)
    ON DELETE CASCADE ON UPDATE CASCADE
);

-- ---------------------------------------------------------
-- Tabel: kategori
-- ---------------------------------------------------------
CREATE TABLE kategori (
  id_kategori    INT AUTO_INCREMENT PRIMARY KEY,
  id_pengguna    INT NOT NULL,
  nama_kategori  VARCHAR(50) NOT NULL,
  jenis_kategori ENUM('pemasukan','pengeluaran') NOT NULL,
  CONSTRAINT fk_kategori_pengguna FOREIGN KEY (id_pengguna)
    REFERENCES pengguna(id_pengguna)
    ON DELETE CASCADE ON UPDATE CASCADE
);

-- ---------------------------------------------------------
-- Tabel: transaksi
-- ---------------------------------------------------------
CREATE TABLE transaksi (
  id_transaksi    INT AUTO_INCREMENT PRIMARY KEY,
  id_pengguna     INT NOT NULL,
  id_kategori     INT NOT NULL,
  jenis_transaksi ENUM('pemasukan','pengeluaran') NOT NULL,
  jumlah          DECIMAL(12,2) NOT NULL,
  tanggal         DATE NOT NULL,
  keterangan      VARCHAR(255),
  created_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_transaksi_pengguna FOREIGN KEY (id_pengguna)
    REFERENCES pengguna(id_pengguna)
    ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT fk_transaksi_kategori FOREIGN KEY (id_kategori)
    REFERENCES kategori(id_kategori)
    ON DELETE RESTRICT ON UPDATE CASCADE,
  CONSTRAINT chk_jumlah_positif CHECK (jumlah > 0)
);

-- ---------------------------------------------------------
-- Tabel: anggaran
-- ---------------------------------------------------------
CREATE TABLE anggaran (
  id_anggaran    INT AUTO_INCREMENT PRIMARY KEY,
  id_pengguna    INT NOT NULL,
  id_kategori    INT NOT NULL,
  batas_anggaran DECIMAL(12,2) NOT NULL,
  periode        CHAR(7) NOT NULL, -- format YYYY-MM
  CONSTRAINT fk_anggaran_pengguna FOREIGN KEY (id_pengguna)
    REFERENCES pengguna(id_pengguna)
    ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT fk_anggaran_kategori FOREIGN KEY (id_kategori)
    REFERENCES kategori(id_kategori)
    ON DELETE CASCADE ON UPDATE CASCADE,
  CONSTRAINT chk_batas_positif CHECK (batas_anggaran > 0)
);

-- ---------------------------------------------------------
-- Tabel: notifikasi
-- ---------------------------------------------------------
CREATE TABLE notifikasi (
  id_notifikasi   INT AUTO_INCREMENT PRIMARY KEY,
  id_anggaran     INT NOT NULL,
  pesan           VARCHAR(255) NOT NULL,
  tanggal_dikirim TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  status_dibaca   BOOLEAN NOT NULL DEFAULT FALSE,
  CONSTRAINT fk_notifikasi_anggaran FOREIGN KEY (id_anggaran)
    REFERENCES anggaran(id_anggaran)
    ON DELETE CASCADE ON UPDATE CASCADE
);

-- =========================================================
-- DATA CONTOH
-- =========================================================

-- pengguna (1 record — aplikasi personal, satu akun utama)
INSERT INTO pengguna (nama, email, password) VALUES
('Siti Aulia', 'siti.aulia@mail.com', 'hash_siti_aulia');

-- orang_tua (2 record, keduanya ditautkan ke akun Siti Aulia)
INSERT INTO orang_tua (id_pengguna, nama, email, password) VALUES
(1, 'Wawan', 'wawan@mail.com', 'hash_wawan'),
(1, 'Kokom', 'kokom@mail.com', 'hash_kokom');

-- kategori (5 record, seluruhnya milik Siti Aulia)
INSERT INTO kategori (id_pengguna, nama_kategori, jenis_kategori) VALUES
(1, 'Makanan', 'pengeluaran'),
(1, 'Transportasi', 'pengeluaran'),
(1, 'Hiburan', 'pengeluaran'),
(1, 'Tagihan', 'pengeluaran'),
(1, 'Gaji', 'pemasukan');

-- transaksi (10 record, seluruhnya milik Siti Aulia)
INSERT INTO transaksi (id_pengguna, id_kategori, jenis_transaksi, jumlah, tanggal, keterangan) VALUES
(1, 5, 'pemasukan', 3000000.00, '2026-01-01', 'Gaji bulanan'),
(1, 1, 'pengeluaran', 25000.00, '2026-01-10', 'Makan siang'),
(1, 2, 'pengeluaran', 15000.00, '2026-01-10', 'Ojek online'),
(1, 4, 'pengeluaran', 150000.00, '2026-01-05', 'Tagihan listrik'),
(1, 3, 'pengeluaran', 50000.00, '2026-01-12', 'Nonton bioskop'),
(1, 1, 'pengeluaran', 30000.00, '2026-01-13', 'Makan malam'),
(1, 2, 'pengeluaran', 12000.00, '2026-01-14', 'Ojek online'),
(1, 1, 'pengeluaran', 20000.00, '2026-01-11', 'Sarapan'),
(1, 1, 'pengeluaran', 27000.00, '2026-01-15', 'Makan siang'),
(1, 4, 'pengeluaran', 75000.00, '2026-01-16', 'Tagihan internet');

-- anggaran (4 record, satu per kategori pengeluaran milik Siti Aulia)
INSERT INTO anggaran (id_pengguna, id_kategori, batas_anggaran, periode) VALUES
(1, 1, 300000.00, '2026-01'),
(1, 2, 150000.00, '2026-01'),
(1, 3, 100000.00, '2026-01'),
(1, 4, 250000.00, '2026-01');

-- notifikasi (2 record contoh)
INSERT INTO notifikasi (id_anggaran, pesan, status_dibaca) VALUES
(1, 'Pengeluaran kategori Makanan sudah mencapai 80% dari batas anggaran', FALSE),
(4, 'Pengeluaran kategori Tagihan sudah mencapai 90% dari batas anggaran', FALSE);


-- =========================================================
-- AKTIVITAS 9 — UJI STRUKTUR DATABASE
-- Jalankan satu per satu untuk melihat perilaku constraint.
-- =========================================================

-- Pengujian 1: Primary key duplikat (harus GAGAL)
-- INSERT INTO pengguna (id_pengguna, nama, email, password)
-- VALUES (1, 'Duplikat Test', 'duplikat@mail.com', 'hash');

-- Pengujian 2: Foreign key tanpa induk (harus GAGAL)
-- INSERT INTO transaksi (id_pengguna, id_kategori, jenis_transaksi, jumlah, tanggal)
-- VALUES (999, 1, 'pengeluaran', 10000, '2026-01-20');

-- Pengujian 3: Update data induk, cek efek ke tabel anak
-- UPDATE pengguna SET nama = 'Budi Santoso Update' WHERE id_pengguna = 1;
-- SELECT * FROM kategori WHERE id_pengguna = 1;

-- Pengujian 4: Banyak transaksi untuk satu pengguna (membuktikan 1:N)
-- SELECT * FROM transaksi WHERE id_pengguna = 1;
