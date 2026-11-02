def tambah(db, id_pengguna, id_kategori, jenis, jumlah, tanggal, keterangan):
    cur = db.execute(
        "INSERT INTO transaksi (id_pengguna, id_kategori, jenis_transaksi, jumlah, tanggal, keterangan) "
        "VALUES (?,?,?,?,?,?)", (id_pengguna, id_kategori, jenis, jumlah, tanggal, keterangan or None))
    db.commit()
    return cur.lastrowid


def ambil(db, id_transaksi, id_pengguna):
    return db.execute(
        "SELECT t.*, k.nama_kategori FROM transaksi t JOIN kategori k ON k.id_kategori = t.id_kategori "
        "WHERE t.id_transaksi = ? AND t.id_pengguna = ?", (id_transaksi, id_pengguna)).fetchone()


def ubah(db, id_transaksi, id_kategori, jenis, jumlah, tanggal, keterangan):
    db.execute("UPDATE transaksi SET id_kategori=?, jenis_transaksi=?, jumlah=?, tanggal=?, keterangan=? "
               "WHERE id_transaksi=?", (id_kategori, jenis, jumlah, tanggal, keterangan or None, id_transaksi))
    db.commit()


def hapus(db, id_transaksi):
    db.execute("DELETE FROM transaksi WHERE id_transaksi=?", (id_transaksi,))
    db.commit()


def daftar(db, id_pengguna):
    """Seluruh transaksi milik pengguna, terbaru di atas."""
    return db.execute(
        "SELECT t.*, k.nama_kategori FROM transaksi t JOIN kategori k ON k.id_kategori = t.id_kategori "
        "WHERE t.id_pengguna = ? ORDER BY t.tanggal DESC, t.id_transaksi DESC", (id_pengguna,)).fetchall()
