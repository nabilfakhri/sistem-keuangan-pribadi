"""Status anggaran (UC-08) dan notifikasi anggaran (UC-09, BR-05)."""
from datetime import date


def periode_acuan(db, id_pengguna):
    """Bulan transaksi terbaru milik pengguna; jika belum ada transaksi, bulan berjalan."""
    r = db.execute("SELECT MAX(substr(tanggal,1,7)) FROM transaksi WHERE id_pengguna = ?", (id_pengguna,)).fetchone()[0]
    return r or date.today().strftime("%Y-%m")


def daftar_periode(db, id_pengguna):
    p = {r[0] for r in db.execute(
        "SELECT DISTINCT substr(tanggal,1,7) FROM transaksi WHERE id_pengguna = ?", (id_pengguna,))}
    p.add(periode_acuan(db, id_pengguna))
    p.add(date.today().strftime("%Y-%m"))
    return sorted(p, reverse=True)


def label_status(terpakai, batas):
    """Aman < 80%, Mendekati batas 80-99%, Melebihi batas >= 100% (sesuai prototype Modul 6)."""
    if terpakai * 100 >= 100 * batas:
        return "over", "Melebihi batas"
    if terpakai * 100 >= 80 * batas:
        return "warn", "Mendekati batas"
    return "ok", "Aman"


_SQL_STATUS = (
    "SELECT a.id_anggaran, a.id_kategori, k.nama_kategori, a.batas_anggaran, a.periode, "
    "COALESCE((SELECT SUM(t.jumlah) FROM transaksi t WHERE t.id_pengguna = a.id_pengguna "
    "AND t.id_kategori = a.id_kategori AND t.jenis_transaksi = 'pengeluaran' "
    "AND substr(t.tanggal,1,7) = a.periode), 0) AS terpakai "
    "FROM anggaran a JOIN kategori k ON k.id_kategori = a.id_kategori "
    "WHERE a.id_pengguna = ? AND a.periode = ?")


def status_anggaran(db, id_pengguna, periode):
    hasil = []
    for r in db.execute(_SQL_STATUS + " ORDER BY k.nama_kategori", (id_pengguna, periode)):
        kelas, label = label_status(r["terpakai"], r["batas_anggaran"])
        persen = int(r["terpakai"] * 100 / r["batas_anggaran"])
        hasil.append({**dict(r), "persen": persen, "kelas": kelas, "label": label,
                      "lebar": min(persen, 100)})
    return hasil


def simpan_batas(db, id_pengguna, id_kategori, periode, batas):
    """Satu anggaran per (pengguna, kategori, periode): jika sudah ada diperbarui."""
    ada = db.execute("SELECT id_anggaran FROM anggaran WHERE id_pengguna=? AND id_kategori=? AND periode=?",
                     (id_pengguna, id_kategori, periode)).fetchone()
    if ada:
        db.execute("UPDATE anggaran SET batas_anggaran = ? WHERE id_anggaran = ?", (batas, ada["id_anggaran"]))
    else:
        db.execute("INSERT INTO anggaran (id_pengguna, id_kategori, batas_anggaran, periode) VALUES (?,?,?,?)",
                   (id_pengguna, id_kategori, batas, periode))
    db.commit()


def evaluasi_notifikasi(db, id_pengguna, id_kategori, periode):
    """Membuat notifikasi saat pemakaian mencapai 80% dan 100%. BR-05: tiap ambang hanya sekali per
    anggaran (dijamin UNIQUE(id_anggaran, ambang_persen) + INSERT OR IGNORE). Mengembalikan ambang baru."""
    r = db.execute(_SQL_STATUS + " AND a.id_kategori = ?", (id_pengguna, periode, id_kategori)).fetchone()
    if r is None:
        return []
    persen = int(r["terpakai"] * 100 / r["batas_anggaran"])
    baru = []
    for ambang in (80, 100):
        if r["terpakai"] * 100 >= ambang * r["batas_anggaran"]:
            if ambang == 80:
                pesan = f"Pengeluaran kategori {r['nama_kategori']} sudah mencapai {persen}% dari batas anggaran"
            else:
                pesan = f"Pengeluaran kategori {r['nama_kategori']} melebihi batas anggaran ({persen}%)"
            cur = db.execute("INSERT OR IGNORE INTO notifikasi (id_anggaran, ambang_persen, pesan) VALUES (?,?,?)",
                             (r["id_anggaran"], ambang, pesan))
            if cur.rowcount:
                baru.append(ambang)
    db.commit()
    return baru
