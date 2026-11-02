-- Data contoh (sama dengan Modul 5). Kolom password diisi hash oleh perintah init-db.
INSERT INTO pengguna (nama, email, password) VALUES
('Siti Aulia', 'siti.aulia@mail.com', 'PLACEHOLDER');

INSERT INTO orang_tua (id_pengguna, nama, email, password) VALUES
(1, 'Wawan', 'wawan@mail.com', 'PLACEHOLDER'),
(1, 'Kokom', 'kokom@mail.com', 'PLACEHOLDER');

INSERT INTO kategori (id_pengguna, nama_kategori, jenis_kategori) VALUES
(1, 'Makanan', 'pengeluaran'),
(1, 'Transportasi', 'pengeluaran'),
(1, 'Hiburan', 'pengeluaran'),
(1, 'Tagihan', 'pengeluaran'),
(1, 'Gaji', 'pemasukan');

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

INSERT INTO anggaran (id_pengguna, id_kategori, batas_anggaran, periode) VALUES
(1, 1, 300000.00, '2026-01'),
(1, 2, 150000.00, '2026-01'),
(1, 3, 100000.00, '2026-01'),
(1, 4, 250000.00, '2026-01');

-- Catatan: notifikasi Makanan 80% pada data Modul 5 dihapus karena pemakaian riil Makanan hanya 34%
-- (Rp102.000 dari Rp300.000). Notifikasi harus selaras dengan data transaksi.
INSERT INTO notifikasi (id_anggaran, ambang_persen, pesan, status_dibaca) VALUES
(4, 80, 'Pengeluaran kategori Tagihan sudah mencapai 90% dari batas anggaran', 0);
