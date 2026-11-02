-- =========================================================
-- Skema database keuangan_pribadi (SQLite)
-- Diterjemahkan dari database/keuangan_pribadi.sql (Modul 5, MySQL/MariaDB).
-- Perbedaan sintaks:  AUTO_INCREMENT -> AUTOINCREMENT,  ENUM -> CHECK ... IN (...),
--                     BOOLEAN -> INTEGER (0/1),  TIMESTAMP -> TEXT (CURRENT_TIMESTAMP).
-- Penambahan: kolom notifikasi.ambang_persen (untuk BR-05, lihat catatan perubahan Modul 7).
-- =========================================================
PRAGMA foreign_keys = ON;

DROP TABLE IF EXISTS notifikasi;
DROP TABLE IF EXISTS anggaran;
DROP TABLE IF EXISTS transaksi;
DROP TABLE IF EXISTS kategori;
DROP TABLE IF EXISTS orang_tua;
DROP TABLE IF EXISTS pengguna;

CREATE TABLE pengguna (
  id_pengguna INTEGER PRIMARY KEY AUTOINCREMENT,
  nama        VARCHAR(100) NOT NULL,
  email       VARCHAR(100) NOT NULL UNIQUE,
  password    VARCHAR(255) NOT NULL,
  created_at  TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE orang_tua (
  id_orang_tua INTEGER PRIMARY KEY AUTOINCREMENT,
  id_pengguna  INTEGER NOT NULL,
  nama         VARCHAR(100) NOT NULL,
  email        VARCHAR(100) NOT NULL UNIQUE,
  password     VARCHAR(255) NOT NULL,
  FOREIGN KEY (id_pengguna) REFERENCES pengguna(id_pengguna)
    ON DELETE CASCADE ON UPDATE CASCADE
);

CREATE TABLE kategori (
  id_kategori    INTEGER PRIMARY KEY AUTOINCREMENT,
  id_pengguna    INTEGER NOT NULL,
  nama_kategori  VARCHAR(50) NOT NULL,
  jenis_kategori VARCHAR(11) NOT NULL CHECK (jenis_kategori IN ('pemasukan','pengeluaran')),
  FOREIGN KEY (id_pengguna) REFERENCES pengguna(id_pengguna)
    ON DELETE CASCADE ON UPDATE CASCADE
);

CREATE TABLE transaksi (
  id_transaksi    INTEGER PRIMARY KEY AUTOINCREMENT,
  id_pengguna     INTEGER NOT NULL,
  id_kategori     INTEGER NOT NULL,
  jenis_transaksi VARCHAR(11) NOT NULL CHECK (jenis_transaksi IN ('pemasukan','pengeluaran')),
  jumlah          DECIMAL(12,2) NOT NULL CHECK (jumlah > 0),
  tanggal         DATE NOT NULL,
  keterangan      VARCHAR(255),
  created_at      TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (id_pengguna) REFERENCES pengguna(id_pengguna)
    ON DELETE CASCADE ON UPDATE CASCADE,
  FOREIGN KEY (id_kategori) REFERENCES kategori(id_kategori)
    ON DELETE RESTRICT ON UPDATE CASCADE
);

CREATE TABLE anggaran (
  id_anggaran    INTEGER PRIMARY KEY AUTOINCREMENT,
  id_pengguna    INTEGER NOT NULL,
  id_kategori    INTEGER NOT NULL,
  batas_anggaran DECIMAL(12,2) NOT NULL CHECK (batas_anggaran > 0),
  periode        CHAR(7) NOT NULL, -- format YYYY-MM
  FOREIGN KEY (id_pengguna) REFERENCES pengguna(id_pengguna)
    ON DELETE CASCADE ON UPDATE CASCADE,
  FOREIGN KEY (id_kategori) REFERENCES kategori(id_kategori)
    ON DELETE CASCADE ON UPDATE CASCADE
);

CREATE TABLE notifikasi (
  id_notifikasi   INTEGER PRIMARY KEY AUTOINCREMENT,
  id_anggaran     INTEGER NOT NULL,
  ambang_persen   INTEGER NOT NULL CHECK (ambang_persen IN (80,100)),
  pesan           VARCHAR(255) NOT NULL,
  tanggal_dikirim TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  status_dibaca   INTEGER NOT NULL DEFAULT 0 CHECK (status_dibaca IN (0,1)),
  UNIQUE (id_anggaran, ambang_persen),
  FOREIGN KEY (id_anggaran) REFERENCES anggaran(id_anggaran)
    ON DELETE CASCADE ON UPDATE CASCADE
);
