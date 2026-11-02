"""Perhitungan saldo dan ringkasan dari tabel transaksi (BR-04: saldo hanya berasal dari transaksi)."""


def total_per_jenis(db, id_pengguna, periode=None):
    sql = ("SELECT "
           "COALESCE(SUM(CASE WHEN jenis_transaksi='pemasukan' THEN jumlah END),0) AS pemasukan, "
           "COALESCE(SUM(CASE WHEN jenis_transaksi='pengeluaran' THEN jumlah END),0) AS pengeluaran "
           "FROM transaksi WHERE id_pengguna = ?")
    params = [id_pengguna]
    if periode:
        sql += " AND substr(tanggal,1,7) = ?"
        params.append(periode)
    r = db.execute(sql, params).fetchone()
    return {"pemasukan": r["pemasukan"], "pengeluaran": r["pengeluaran"],
            "saldo": r["pemasukan"] - r["pengeluaran"]}


def saldo(db, id_pengguna):
    return total_per_jenis(db, id_pengguna)["saldo"]
