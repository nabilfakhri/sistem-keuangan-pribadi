"""Pemeriksaan final (LKM 10.3): memastikan aplikasi siap didemonstrasikan. Hasil dicetak sebagai checklist."""
import os, re, sqlite3, sys, tempfile, threading, urllib.request
from datetime import date

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from app import create_app
from app.db import get_db, init_db

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
tmp = tempfile.mkdtemp(); dbp = os.path.join(tmp, "final.db")
app = create_app({"TESTING": True, "PROPAGATE_EXCEPTIONS": False, "DATABASE": dbp})
with app.app_context():
    init_db()
tok = lambda h: re.search(r'name="_csrf" value="([^"]+)"', h).group(1)
def login(c, email="siti.aulia@mail.com", sandi="siti12345", peran="pengguna"):
    return c.post("/login", data={"_csrf": tok(c.get("/login").get_data(as_text=True)), "peran": peran, "email": email, "password": sandi})
def q(sql, *p):
    with app.app_context():
        return [tuple(r) for r in get_db().execute(sql, p).fetchall()]

AWAL = {t: q(f"select count(*) from {t}")[0][0] for t in ("pengguna", "orang_tua", "kategori", "transaksi", "anggaran", "notifikasi")}
HASIL = []
def cek(kelompok, butir, fn):
    try:
        ok, bukti = fn()
    except Exception as e:
        ok, bukti = False, f"Exception {type(e).__name__}: {e}"
    HASIL.append((kelompok, butir, "OK" if ok else "GAGAL", bukti))

# ---- Aplikasi ----
from werkzeug.serving import make_server
srv = make_server("127.0.0.1", 5098, app); threading.Thread(target=srv.serve_forever, daemon=True).start()
def jalan():
    r = urllib.request.urlopen("http://127.0.0.1:5098/login", timeout=5)
    return r.status == 200, f"GET /login lewat server HTTP sungguhan -> {r.status}"
cek("Aplikasi", "aplikasi dapat dijalankan", jalan)
def dbada():
    n = {t: q(f"select count(*) from {t}")[0][0] for t in ("pengguna", "orang_tua", "kategori", "transaksi", "anggaran", "notifikasi")}
    return all(v > 0 for v in n.values()), f"6 tabel terisi: {n}"
cek("Aplikasi", "database tersedia", dbada)
c = app.test_client()
cek("Aplikasi", "login berfungsi", lambda: ((r := login(c)).status_code == 302 and r.headers["Location"] == "/dashboard", f"login pengguna -> {r.status_code} {r.headers.get('Location')}"))
def role():
    co = app.test_client(); login(co, "wawan@mail.com", "wawan12345", "orang_tua")
    a = co.get("/ringkasan").status_code; b = co.get("/kategori").status_code; d = co.post("/transaksi/simpan", data={"_csrf": tok(co.get("/ringkasan").get_data(as_text=True))}).status_code
    e = c.get("/ringkasan").status_code
    return (a, b, d, e) == (200, 403, 403, 403), f"orang tua: /ringkasan {a}, /kategori {b}, POST transaksi {d}; pengguna membuka /ringkasan {e}"
cek("Aplikasi", "role berjalan", role)
def master():
    t = tok(c.get("/kategori/baru").get_data(as_text=True))
    r = c.post("/kategori/baru", data={"_csrf": t, "nama_kategori": "Cek Final", "jenis_kategori": "pengeluaran"})
    idk = q("select id_kategori from kategori where nama_kategori='Cek Final'")[0][0]
    c.post(f"/kategori/{idk}/ubah", data={"_csrf": t, "nama_kategori": "Cek Final 2", "jenis_kategori": "pengeluaran"})
    c.post(f"/kategori/{idk}/hapus", data={"_csrf": t})
    return q("select count(*) from kategori where id_kategori=?", idk)[0][0] == 0, "kategori ditambah, diubah, dihapus"
cek("Aplikasi", "master data berfungsi", master)
def trx():
    t = tok(c.get("/transaksi/baru").get_data(as_text=True)); n0 = q("select count(*) from transaksi")[0][0]
    r = c.post("/transaksi/simpan", data={"_csrf": t, "jenis_transaksi": "pengeluaran", "id_kategori": "1", "jumlah": "28.000", "tanggal": "2026-01-21", "keterangan": "cek final"})
    return q("select count(*) from transaksi")[0][0] == n0 + 1 and q("select jumlah from transaksi order by id_transaksi desc limit 1")[0][0] == 28000, f"transaksi tersimpan (jumlah 28.000 terbaca 28000), {n0} -> {n0 + 1}"
cek("Aplikasi", "transaksi berfungsi", trx)
def valid():
    t = tok(c.get("/transaksi/baru").get_data(as_text=True)); n0 = q("select count(*) from transaksi")[0][0]
    r = c.post("/transaksi/simpan", data={"_csrf": t, "jenis_transaksi": "pengeluaran", "id_kategori": "1", "jumlah": "0", "tanggal": "2026-01-21"})
    return q("select count(*) from transaksi")[0][0] == n0 and "lebih besar dari 0" in r.get_data(as_text=True), "jumlah 0 ditolak; jumlah transaksi tidak bertambah"
cek("Aplikasi", "validasi berfungsi", valid)
cek("Aplikasi", "dashboard berfungsi", lambda: ((h := c.get("/dashboard").get_data(as_text=True)) and "Rp 2.568.000" in h, "dashboard menampilkan saldo terbaru Rp 2.568.000 setelah transaksi cek final"))
cek("Aplikasi", "laporan berfungsi", lambda: ((h := c.get("/laporan?periode=2026-01").get_data(as_text=True)) and "Rp 432.000" in h, "laporan 2026-01 total pengeluaran Rp 432.000 (404.000 + 28.000)"))

# ---- Demonstrasi ----
cek("Demonstrasi", "akun demo tersedia", lambda: (q("select count(*) from pengguna")[0][0] == 1 and q("select count(*) from orang_tua")[0][0] == 2, "1 akun pengguna dan 2 akun orang tua (lihat README)"))
cek("Demonstrasi", "data contoh tersedia", lambda: ((AWAL["kategori"], AWAL["transaksi"], AWAL["anggaran"], AWAL["notifikasi"]) == (5, 10, 4, 1), f"setelah init-db: {AWAL}"))
def integritas():
    with app.app_context():
        db = get_db(); ic = db.execute("PRAGMA integrity_check").fetchone()[0]; fk = db.execute("PRAGMA foreign_key_check").fetchall()
    return ic == "ok" and not fk, f"integrity_check = {ic}; foreign_key_check = {len(fk)} pelanggaran"
cek("Demonstrasi", "database dapat diakses", integritas)
def offline():
    ext = []
    for base, _, files in os.walk(os.path.join(ROOT, "app")):
        for f in files:
            if f.endswith((".html", ".css", ".js")):
                for m in re.findall(r"https?://[^\s\"')]+", open(os.path.join(base, f), encoding="utf-8").read()):
                    ext.append((f, m))
    return not ext, "tidak ada URL eksternal pada template/CSS/JS" if not ext else f"URL eksternal: {ext}"
cek("Demonstrasi", "aplikasi tidak bergantung pada internet", offline)
srv.shutdown()

lebar = max(len(h[1]) for h in HASIL)
for k, b, s, bukti in HASIL:
    print(f"[{s:^6}] {k:<12}{b:<{lebar + 2}}{bukti}")
print(f"\nTotal {len(HASIL)} butir | OK {sum(1 for h in HASIL if h[2] == 'OK')} | GAGAL {sum(1 for h in HASIL if h[2] != 'OK')}")
