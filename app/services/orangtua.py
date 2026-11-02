"""Ringkasan keuangan anak untuk Orang Tua (UC-10). Hanya membaca data; tidak ada operasi tulis (BR-06)."""
from datetime import date, timedelta


def tanggal_acuan(db, id_pengguna):
    return db.execute("SELECT MAX(tanggal) FROM transaksi WHERE id_pengguna = ?", (id_pengguna,)).fetchone()[0]


def ringkasan_anak(db, id_pengguna, mode):
    """mode 'bulanan' = bulan dari transaksi terakhir; 'mingguan' = 7 hari yang berakhir pada transaksi terakhir."""
    acuan = tanggal_acuan(db, id_pengguna)
    if acuan is None:
        return None
    akhir = date.fromisoformat(acuan)
    if mode == "mingguan":
        awal = akhir - timedelta(days=6)
        label = f"{awal.isoformat()} s.d. {akhir.isoformat()}"
        where, par = "t.tanggal BETWEEN ? AND ?", [awal.isoformat(), akhir.isoformat()]
    else:
        label = acuan[:7]
        where, par = "substr(t.tanggal,1,7) = ?", [acuan[:7]]
    r = db.execute(
        "SELECT COALESCE(SUM(CASE WHEN t.jenis_transaksi='pemasukan' THEN t.jumlah END),0) AS masuk, "
        "COALESCE(SUM(CASE WHEN t.jenis_transaksi='pengeluaran' THEN t.jumlah END),0) AS keluar, COUNT(*) AS n "
        f"FROM transaksi t WHERE t.id_pengguna = ? AND {where}", [id_pengguna] + par).fetchone()
    kat = db.execute(
        "SELECT k.nama_kategori, SUM(t.jumlah) AS total FROM transaksi t JOIN kategori k ON k.id_kategori = t.id_kategori "
        f"WHERE t.id_pengguna = ? AND t.jenis_transaksi = 'pengeluaran' AND {where} GROUP BY t.id_kategori ORDER BY total DESC",
        [id_pengguna] + par).fetchall()
    saldo = db.execute(
        "SELECT COALESCE(SUM(CASE WHEN jenis_transaksi='pemasukan' THEN jumlah ELSE -jumlah END),0) "
        "FROM transaksi WHERE id_pengguna = ?", (id_pengguna,)).fetchone()[0]
    return {"label": label, "pemasukan": r["masuk"], "pengeluaran": r["keluar"], "n": r["n"],
            "saldo": saldo, "kategori": kat}
