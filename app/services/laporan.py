"""Laporan pengeluaran per kategori (UC-07): Database -> Query -> Pengolahan -> Laporan."""


def pengeluaran_per_kategori(db, id_pengguna, periode):
    rows = db.execute(
        "SELECT k.nama_kategori, SUM(t.jumlah) AS total, COUNT(*) AS jml, "
        "(SELECT a.batas_anggaran FROM anggaran a WHERE a.id_pengguna = t.id_pengguna "
        " AND a.id_kategori = t.id_kategori AND a.periode = ?) AS batas "
        "FROM transaksi t JOIN kategori k ON k.id_kategori = t.id_kategori "
        "WHERE t.id_pengguna = ? AND t.jenis_transaksi = 'pengeluaran' AND substr(t.tanggal,1,7) = ? "
        "GROUP BY t.id_kategori ORDER BY total DESC", (periode, id_pengguna, periode)).fetchall()
    total = sum(r["total"] for r in rows)
    hasil = []
    for r in rows:
        hasil.append({**dict(r), "persen": round(r["total"] * 100 / total) if total else 0})
    return hasil, total
