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


def daftar(db, id_pengguna, q="", id_kategori="", periode="", jenis=""):
    """Transaksi milik pengguna (terbaru di atas) dengan pencarian dan filter opsional."""
    sql = ("SELECT t.*, k.nama_kategori FROM transaksi t JOIN kategori k ON k.id_kategori = t.id_kategori "
           "WHERE t.id_pengguna = ?")
    params = [id_pengguna]
    if q:
        sql += " AND (t.keterangan LIKE ? OR k.nama_kategori LIKE ?)"
        params += [f"%{q}%", f"%{q}%"]
    if id_kategori:
        sql += " AND t.id_kategori = ?"
        params.append(id_kategori)
    if periode:
        sql += " AND substr(t.tanggal,1,7) = ?"
        params.append(periode)
    if jenis in ("pemasukan", "pengeluaran"):
        sql += " AND t.jenis_transaksi = ?"
        params.append(jenis)
    sql += " ORDER BY t.tanggal DESC, t.id_transaksi DESC"
    return db.execute(sql, params).fetchall()


def daftar_periode(db, id_pengguna):
    return [r[0] for r in db.execute(
        "SELECT DISTINCT substr(tanggal,1,7) FROM transaksi WHERE id_pengguna = ? ORDER BY 1 DESC",
        (id_pengguna,))]
