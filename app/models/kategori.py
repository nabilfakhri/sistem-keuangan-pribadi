def daftar(db, id_pengguna):
    return db.execute(
        "SELECT k.*, (SELECT COUNT(*) FROM transaksi t WHERE t.id_kategori = k.id_kategori) AS jml_transaksi "
        "FROM kategori k WHERE k.id_pengguna = ? ORDER BY k.jenis_kategori DESC, k.nama_kategori",
        (id_pengguna,)).fetchall()


def ambil(db, id_kategori, id_pengguna):
    return db.execute("SELECT * FROM kategori WHERE id_kategori = ? AND id_pengguna = ?",
                      (id_kategori, id_pengguna)).fetchone()


def nama_sudah_ada(db, id_pengguna, nama, kecuali_id=None):
    """Pengecekan nama kembar tanpa membedakan huruf besar/kecil ('Makanan' = 'makanan')."""
    baru = nama.casefold()
    for r in db.execute("SELECT id_kategori, nama_kategori FROM kategori WHERE id_pengguna = ?", (id_pengguna,)):
        if r["id_kategori"] != kecuali_id and r["nama_kategori"].casefold() == baru:
            return True
    return False


def tambah(db, id_pengguna, nama, jenis):
    cur = db.execute("INSERT INTO kategori (id_pengguna, nama_kategori, jenis_kategori) VALUES (?,?,?)",
                     (id_pengguna, nama, jenis))
    db.commit()
    return cur.lastrowid


def ubah(db, id_kategori, nama, jenis):
    db.execute("UPDATE kategori SET nama_kategori = ?, jenis_kategori = ? WHERE id_kategori = ?",
               (nama, jenis, id_kategori))
    db.commit()


def jumlah_dipakai(db, id_kategori):
    return db.execute("SELECT COUNT(*) FROM transaksi WHERE id_kategori = ?", (id_kategori,)).fetchone()[0]


def hapus(db, id_kategori):
    db.execute("DELETE FROM kategori WHERE id_kategori = ?", (id_kategori,))
    db.commit()
