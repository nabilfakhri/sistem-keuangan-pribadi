"""Uji performa sederhana NFR-02: halaman utama < 2 detik dengan ribuan baris transaksi."""
import os, re, sys, tempfile, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from app import create_app
from app.db import get_db, init_db

tmp = tempfile.mkdtemp()
app = create_app({"TESTING": True, "DATABASE": os.path.join(tmp, "perf.db")})
with app.app_context():
    init_db()
    db = get_db()
    rows = []
    for i in range(5000):
        bulan = 1 + i % 12
        hari = 1 + i % 28
        rows.append((1, 1 + i % 4, "pengeluaran", 1000 + (i % 50) * 500, f"2025-{bulan:02d}-{hari:02d}", f"data uji {i}"))
    db.executemany("INSERT INTO transaksi (id_pengguna,id_kategori,jenis_transaksi,jumlah,tanggal,keterangan) VALUES (?,?,?,?,?,?)", rows)
    db.commit()
    print("Jumlah transaksi di database:", db.execute("select count(*) from transaksi").fetchone()[0])
c = app.test_client()
t = re.search(r'name="_csrf" value="([^"]+)"', c.get("/login").get_data(as_text=True)).group(1)
c.post("/login", data={"_csrf": t, "peran": "pengguna", "email": "siti.aulia@mail.com", "password": "siti12345"})
print(f"{'Halaman':<42}{'Waktu respons':>14}  Status")
for nama, url in (("Dashboard (saldo + indikator)", "/dashboard?periode=2025-06"), ("Riwayat (semua data, tanpa filter)", "/riwayat"),
                  ("Riwayat (kata kunci 'data uji 4999')", "/riwayat?q=data+uji+4999"), ("Laporan per kategori", "/laporan?periode=2025-06"),
                  ("Anggaran", "/anggaran?periode=2025-06")):
    waktu = []
    for _ in range(5):
        a = time.perf_counter(); r = c.get(url); waktu.append(time.perf_counter() - a)
    rata = sum(waktu) / len(waktu)
    print(f"{nama:<42}{rata * 1000:>11.0f} ms  {'< 2 detik' if rata < 2 else 'MELEBIHI 2 detik'} (HTTP {r.status_code}, rata-rata 5 kali)")
