def belum_dibaca(db, id_pengguna):
    return db.execute(
        "SELECT n.*, k.nama_kategori FROM notifikasi n JOIN anggaran a ON a.id_anggaran = n.id_anggaran "
        "JOIN kategori k ON k.id_kategori = a.id_kategori "
        "WHERE a.id_pengguna = ? AND n.status_dibaca = 0 ORDER BY n.id_notifikasi DESC", (id_pengguna,)).fetchall()


def tandai_dibaca(db, id_notifikasi, id_pengguna):
    cur = db.execute(
        "UPDATE notifikasi SET status_dibaca = 1 WHERE id_notifikasi = ? AND id_anggaran IN "
        "(SELECT id_anggaran FROM anggaran WHERE id_pengguna = ?)", (id_notifikasi, id_pengguna))
    db.commit()
    return cur.rowcount
