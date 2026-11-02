"""Skrip bukti pengujian fungsi dasar Modul 7 (LKM 2, 3, 4, 5). Dijalankan pada database salinan."""
import os, re, shutil, sqlite3, sys, tempfile
from datetime import date

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from app import create_app
from app.db import get_db, init_db
from app.models import kategori as m_kat

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
tmp = tempfile.mkdtemp()
app = create_app({"TESTING": True, "DATABASE": os.path.join(tmp, "uji.db")})
with app.app_context():
    init_db()

tok = lambda h: re.search(r'name="_csrf" value="([^"]+)"', h).group(1)
def login(c, email, sandi, peran="pengguna"):
    t = tok(c.get("/login").get_data(as_text=True))
    return c.post("/login", data={"_csrf": t, "peran": peran, "email": email, "password": sandi})
def token(c, url):
    return tok(c.get(url).get_data(as_text=True))
def tulis(nama, baris):
    open(os.path.join(OUT, nama), "w", encoding="utf-8").write("\n".join(baris) + "\n")

# ---------------- LKM 2 — Database connection ----------------
L = []
with app.app_context():
    db = get_db()
    L.append("1. Database dapat diakses")
    L.append("   SQLite versi        : " + db.execute("select sqlite_version()").fetchone()[0])
    L.append("   PRAGMA foreign_keys : " + str(db.execute("PRAGMA foreign_keys").fetchone()[0]))
    L.append("   Tabel               : " + ", ".join(r[0] for r in db.execute(
        "select name from sqlite_master where type='table' and name not like 'sqlite_%' order by name")))
    L.append("2. Data dapat dibaca")
    for t in ("pengguna", "orang_tua", "kategori", "transaksi", "anggaran", "notifikasi"):
        L.append(f"   SELECT COUNT(*) FROM {t:<10} -> {db.execute(f'select count(*) from {t}').fetchone()[0]}")
    L.append("3. Data dapat disimpan")
    idk = m_kat.tambah(db, 1, "Uji Koneksi", "pengeluaran")
    L.append(f"   INSERT kategori 'Uji Koneksi' -> id_kategori = {idk}")
    L.append("   SELECT: " + str(tuple(db.execute("select id_kategori,nama_kategori,jenis_kategori from kategori where id_kategori=?", (idk,)).fetchone())))
    L.append("4. Data dapat diperbarui")
    m_kat.ubah(db, idk, "Uji Koneksi (ubah)", "pengeluaran")
    L.append("   UPDATE nama_kategori -> " + db.execute("select nama_kategori from kategori where id_kategori=?", (idk,)).fetchone()[0])
    L.append("5. Data dapat dihapus")
    m_kat.hapus(db, idk)
    L.append("   DELETE kategori id " + str(idk) + " -> sisa baris: " + str(db.execute("select count(*) from kategori where id_kategori=?", (idk,)).fetchone()[0]))
tulis("m7_lkm2.txt", L)

# ---------------- LKM 3 — Authentication ----------------
L = []
c = app.test_client()
r = login(c, "siti.aulia@mail.com", "siti12345")
L.append(f"S1 Login benar            : HTTP {r.status_code}, redirect ke {r.headers.get('Location')}")
L.append(f"   Akses /dashboard       : HTTP {c.get('/dashboard').status_code}")
c = app.test_client()
r = login(c, "siti.aulia@mail.com", "salah123")
L.append(f"S2 Password salah         : HTTP {r.status_code}, pesan 'Email atau kata sandi salah.' = {'Email atau kata sandi salah.' in r.get_data(as_text=True)}")
L.append(f"   Akses /dashboard       : HTTP {c.get('/dashboard').status_code} -> {c.get('/dashboard').headers.get('Location')}")
c = app.test_client()
for u in ("/dashboard", "/kategori", "/transaksi/baru"):
    r = c.get(u)
    L.append(f"S3 Belum login buka {u:<16}: HTTP {r.status_code} -> {r.headers.get('Location')}")
c = app.test_client(); login(c, "siti.aulia@mail.com", "siti12345")
t = token(c, "/dashboard")
r = c.post("/logout", data={"_csrf": t})
L.append(f"S4 Logout                 : HTTP {r.status_code} -> {r.headers.get('Location')}")
r = c.get("/dashboard")
L.append(f"   Akses /dashboard lagi  : HTTP {r.status_code} -> {r.headers.get('Location')}")
c = app.test_client(); r = login(c, "wawan@mail.com", "wawan12345", "orang_tua")
L.append(f"S5 Login orang tua        : HTTP {r.status_code}, redirect ke {r.headers.get('Location')}")
L.append(f"   Orang tua buka /kategori      : HTTP {c.get('/kategori').status_code} (authorization)")
L.append(f"   Orang tua buka /transaksi/baru: HTTP {c.get('/transaksi/baru').status_code} (authorization)")
c = app.test_client()
r = c.post("/login", data={"peran": "pengguna", "email": "siti.aulia@mail.com", "password": "siti12345"})
L.append(f"S6 POST tanpa token CSRF  : HTTP {r.status_code}")
with app.app_context():
    h = get_db().execute("select substr(password,1,30) from pengguna where id_pengguna=1").fetchone()[0]
L.append(f"   Penyimpanan password   : {h}...  (hash, bukan teks asli)")
tulis("m7_lkm3.txt", L)

# ---------------- LKM 4 — CRUD kategori ----------------
L = []
c = app.test_client(); login(c, "siti.aulia@mail.com", "siti12345")
t = token(c, "/kategori/baru")
r = c.post("/kategori/baru", data={"_csrf": t, "nama_kategori": "Pendidikan", "jenis_kategori": "pengeluaran"})
with app.app_context():
    row = tuple(get_db().execute("select id_kategori,nama_kategori,jenis_kategori from kategori where nama_kategori='Pendidikan'").fetchone())
L.append(f"CREATE  POST /kategori/baru            -> HTTP {r.status_code}; baris baru di DB: {row}")
html = c.get("/kategori").get_data(as_text=True)
L.append(f"READ    GET /kategori                  -> HTTP 200; 'Pendidikan' tampil = {'Pendidikan' in html}; jumlah kartu kategori = {html.count('class=\"item\"')}")
idk = row[0]
r = c.post(f"/kategori/{idk}/ubah", data={"_csrf": t, "nama_kategori": "Pendidikan & Buku", "jenis_kategori": "pengeluaran"})
with app.app_context():
    nm = get_db().execute("select nama_kategori from kategori where id_kategori=?", (idk,)).fetchone()[0]
L.append(f"UPDATE  POST /kategori/{idk}/ubah          -> HTTP {r.status_code}; nama di DB sekarang: '{nm}'")
r = c.post(f"/kategori/{idk}/hapus", data={"_csrf": t})
with app.app_context():
    n = get_db().execute("select count(*) from kategori where id_kategori=?", (idk,)).fetchone()[0]
L.append(f"DELETE  POST /kategori/{idk}/hapus         -> HTTP {r.status_code}; sisa baris di DB: {n}")
r = c.post("/kategori/1/hapus", data={"_csrf": t}, follow_redirects=True)
with app.app_context():
    n = get_db().execute("select count(*) from kategori where id_kategori=1").fetchone()[0]
L.append(f"DELETE kategori yang dipakai transaksi -> pesan 'masih dipakai oleh transaksi' = {'masih dipakai oleh transaksi' in r.get_data(as_text=True)}; baris tetap ada = {n == 1}")
L.append("Validasi:")
for nama, jenis, ket in (("", "pengeluaran", "kosong (required)"), ("x" * 51, "pengeluaran", "51 karakter (range)"),
                         ("Makanan", "pengeluaran", "duplikat"), ("Baru", "lainnya", "jenis tidak valid")):
    r = c.post("/kategori/baru", data={"_csrf": t, "nama_kategori": nama, "jenis_kategori": jenis})
    pesan = re.findall(r'class="err">([^<]+)<', r.get_data(as_text=True))
    L.append(f"   {ket:<22} -> HTTP {r.status_code}; pesan: {pesan}")
tulis("m7_lkm4.txt", L)

# ---------------- LKM 5 — Core module UC-01 ----------------
L = []
c = app.test_client(); login(c, "siti.aulia@mail.com", "siti12345")
t = token(c, "/transaksi/baru")
hari = date.today().isoformat()
base = {"_csrf": t, "jenis_transaksi": "pengeluaran", "id_kategori": "1", "jumlah": "28000", "tanggal": hari, "keterangan": "Makan siang uji"}
with app.app_context():
    db = get_db()
    sebelum = db.execute("select count(*) from transaksi").fetchone()[0]
    from app.services import ringkasan
    saldo0 = ringkasan.saldo(db, 1)
L.append(f"Kondisi awal: {sebelum} transaksi, saldo = {saldo0}")
r = c.post("/transaksi/konfirmasi", data=base)
L.append(f"1 Input+Validation  POST /transaksi/konfirmasi -> HTTP {r.status_code}, halaman konfirmasi tampil = {'Simpan transaksi' in r.get_data(as_text=True)}")
r = c.post("/transaksi/simpan", data=base)
L.append(f"2 Processing        POST /transaksi/simpan     -> HTTP {r.status_code}, redirect ke {r.headers.get('Location')}")
with app.app_context():
    db = get_db()
    row = tuple(db.execute("select id_transaksi,id_pengguna,id_kategori,jenis_transaksi,jumlah,tanggal,keterangan from transaksi order by id_transaksi desc limit 1").fetchone())
    sesudah = db.execute("select count(*) from transaksi").fetchone()[0]
    saldo1 = ringkasan.saldo(db, 1)
L.append(f"3 Database          baris baru: {row}")
L.append(f"                    jumlah transaksi {sebelum} -> {sesudah}; saldo {saldo0} -> {saldo1} (selisih {saldo0 - saldo1})")
r2 = c.get(r.headers["Location"]); h = r2.get_data(as_text=True)
L.append(f"4 Output            halaman sukses HTTP {r2.status_code}; memuat 'Transaksi tersimpan' = {'Transaksi tersimpan' in h}; saldo baru tampil = {'Rp 2.568.000' in h}")
L.append("Validasi pada core module (tidak boleh menyimpan):")
casos = [("BR-01 kategori kosong", {"id_kategori": ""}), ("BR-02 jumlah = 0", {"jumlah": "0"}),
         ("BR-02 jumlah negatif", {"jumlah": "-5000"}), ("Jumlah bukan angka", {"jumlah": "abc"}),
         ("BR-03 tanggal besok", {"tanggal": "2099-01-01"}), ("Tanggal kosong", {"tanggal": ""}),
         ("Jenis tidak sesuai kategori", {"jenis_transaksi": "pemasukan"})]
for nama, ubah in casos:
    d = dict(base); d.update(ubah)
    r = c.post("/transaksi/simpan", data=d)
    pesan = re.findall(r'class="err">([^<]+)<', r.get_data(as_text=True))
    L.append(f"   {nama:<28} -> HTTP {r.status_code}; pesan: {pesan}")
with app.app_context():
    akhir = get_db().execute("select count(*) from transaksi").fetchone()[0]
L.append(f"Jumlah transaksi setelah semua uji negatif: {akhir} (tidak bertambah dari {sesudah}) = {akhir == sesudah}")
tulis("m7_lkm5.txt", L)
print("selesai")
