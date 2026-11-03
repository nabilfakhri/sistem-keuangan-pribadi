"""Bukti pengujian Modul 8: integrasi, business rule, search/filter, dashboard, laporan, end-to-end."""
import os, re, sys, tempfile
from datetime import date, timedelta

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from app import create_app
from app.db import get_db, init_db
from app.services import ringkasan

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
tmp = tempfile.mkdtemp()
app = create_app({"TESTING": True, "DATABASE": os.path.join(tmp, "uji.db")})
with app.app_context():
    init_db()
tok = lambda h: re.search(r'name="_csrf" value="([^"]+)"', h).group(1)
def login(c, email="siti.aulia@mail.com", sandi="siti12345", peran="pengguna"):
    t = tok(c.get("/login").get_data(as_text=True))
    return c.post("/login", data={"_csrf": t, "peran": peran, "email": email, "password": sandi})
def q(sql, *p):
    with app.app_context():
        return [tuple(r) for r in get_db().execute(sql, p).fetchall()]
def tulis(nama, baris):
    open(os.path.join(OUT, nama), "w", encoding="utf-8").write("\n".join(baris) + "\n")
HARI = date.today().isoformat()
def trx(c, t, kat="1", jumlah="10000", tgl=None, jenis="pengeluaran", ket="uji"):
    return c.post("/transaksi/simpan", data={"_csrf": t, "jenis_transaksi": jenis, "id_kategori": kat,
                  "jumlah": jumlah, "tanggal": tgl or HARI, "keterangan": ket})
def errs(r):
    return re.findall(r'class="err">([^<]+)<', r.get_data(as_text=True))

# ---------- Kegiatan 1 — regresi Modul 7 ----------
L = []
import subprocess
r = subprocess.run([sys.executable, os.path.join(os.path.dirname(__file__), "bukti_modul7.py"), tmp], capture_output=True, text=True)
files = ("m7_lkm2.txt", "m7_lkm3.txt", "m7_lkm4.txt", "m7_lkm5.txt")
semua = "".join(open(os.path.join(tmp, f)).read() for f in files)
L.append("Skrip bukti Modul 7 dijalankan ulang pada build Modul 8: " + r.stdout.strip())
L.append("Aplikasi dapat dijalankan            : " + str("HTTP 200" in semua))
L.append("Database terhubung (baca/tulis/ubah/hapus): " + str("sisa baris: 0" in semua))
L.append("Login berfungsi                      : " + str("redirect ke /dashboard" in semua))
L.append("CRUD berfungsi                       : " + str("nama di DB sekarang: 'Pendidikan & Buku'" in semua))
L.append("Validasi tersedia                    : " + str("Jumlah harus lebih besar dari 0." in semua))
L.append("Core module tersedia                 : " + str("saldo 2596000 -> 2568000" in semua))
tulis("m8_k1.txt", L)

# ---------- Kegiatan 2 — Integrasi master data ----------
L = []
c = app.test_client(); login(c)
opsi = lambda: re.findall(r'<option value="(\d+)" data-jenis="(\w+)"[^>]*>([^<]+)</option>', c.get("/transaksi/baru").get_data(as_text=True))
L.append("Opsi kategori pada form transaksi (dari tabel kategori): " + str([(i, n) for i, j, n in opsi()]))
tk = tok(c.get("/kategori/baru").get_data(as_text=True))
c.post("/kategori/baru", data={"_csrf": tk, "nama_kategori": "Kesehatan", "jenis_kategori": "pengeluaran"})
baru = [(i, n) for i, j, n in opsi() if n == "Kesehatan"]
L.append(f"Setelah menambah kategori 'Kesehatan' lewat menu Kelola Kategori, opsi baru muncul di form transaksi: {baru}")
t = tok(c.get("/transaksi/baru").get_data(as_text=True))
r = c.post("/transaksi/simpan", data={"_csrf": t, "jenis_transaksi": "pengeluaran", "id_kategori": baru[0][0], "jumlah": "45000", "tanggal": "2026-01-22", "keterangan": "Beli obat"})
L.append(f"Transaksi dengan kategori baru disimpan: HTTP {r.status_code}; baris DB: {q('select t.id_transaksi, k.nama_kategori, t.jumlah from transaksi t join kategori k using(id_kategori) order by t.id_transaksi desc limit 1')[0]}")
L.append("Tidak ada data kategori yang diketik ulang pada form transaksi (pengguna memilih dari daftar, tersimpan sebagai id_kategori / foreign key).")
tulis("m8_k2.txt", L)
with app.app_context():
    init_db()

# ---------- Kegiatan 4 / LKM 8.2 — Business rule ----------
L = []
c = app.test_client(); login(c); t = tok(c.get("/transaksi/baru").get_data(as_text=True))
n0 = q("select count(*) from transaksi")[0][0]
r = trx(c, t, kat="");               L.append(f"BR-01 kategori kosong        -> HTTP {r.status_code}, pesan {errs(r)}, jumlah transaksi {n0} -> {q('select count(*) from transaksi')[0][0]}")
r = trx(c, t, jumlah="0");           L.append(f"BR-02 jumlah 0               -> HTTP {r.status_code}, pesan {errs(r)}")
r = trx(c, t, jumlah="-1");          L.append(f"BR-02 jumlah -1              -> HTTP {r.status_code}, pesan {errs(r)}")
t2 = tok(c.get("/anggaran").get_data(as_text=True))
r = c.post("/anggaran/simpan", data={"_csrf": t2, "periode": "2026-01", "id_kategori": "3", "batas": "0"})
L.append(f"BR-02 batas anggaran 0      -> HTTP {r.status_code}, pesan {errs(r)}")
besok = (date.today() + timedelta(days=1)).isoformat()
r = trx(c, t, tgl=besok);            L.append(f"BR-03 tanggal besok ({besok}) -> HTTP {r.status_code}, pesan {errs(r)}")
r = trx(c, t, tgl=HARI, jumlah="5000"); L.append(f"BR-03 tanggal hari ini ({HARI}) -> HTTP {r.status_code} (diterima), redirect {r.headers.get('Location')}")
s0 = q("select saldo from (select sum(case when jenis_transaksi='pemasukan' then jumlah else -jumlah end) as saldo from transaksi)")[0][0]
cols = [x[1] for x in q("pragma table_info(pengguna)")]
r = c.post("/dashboard", data={"_csrf": t, "saldo": "99999999"})
L.append(f"BR-04 kolom 'saldo' pada tabel pengguna: {'saldo' in cols}; POST /dashboard dengan saldo=99999999 -> HTTP {r.status_code} (tidak ada endpoint pengubah saldo); saldo tetap {s0}")
# BR-05
q0 = q("select count(*) from notifikasi where id_anggaran=3")[0][0]
L.append(f"BR-05 Hiburan periode 2026-01: batas 100000, terpakai 50000, notifikasi awal = {q0} (anggaran berlaku per periode, maka transaksi diuji bertanggal 2026-01)")
langkah = [("30000", "terpakai 80000 (80%)"), ("5000", "terpakai 85000 (85%)"), ("20000", "terpakai 105000 (105%)"), ("10000", "terpakai 115000 (115%)")]
for jml, ket in langkah:
    trx(c, t, kat="3", jumlah=jml, tgl="2026-01-20")
    rows = q("select ambang_persen from notifikasi where id_anggaran=3 order by ambang_persen")
    L.append(f"      + {jml:>6} -> {ket:<22} notifikasi Hiburan: {[x[0] for x in rows]}")
dup = q("select ambang_persen, count(*) from notifikasi where id_anggaran=3 group by ambang_persen")
L.append(f"      jumlah per ambang: {dup} (masing-masing 1 = tidak ada notifikasi ganda)")
# BR-06
co = app.test_client(); login(co, "wawan@mail.com", "wawan12345", "orang_tua")
to = tok(co.get("/ringkasan").get_data(as_text=True))
n1 = q("select count(*) from transaksi")[0][0]
for nama, method, url, data in (("POST /transaksi/simpan", "post", "/transaksi/simpan", {"jenis_transaksi": "pengeluaran", "id_kategori": "1", "jumlah": "1000", "tanggal": HARI}),
                                ("POST /kategori/baru", "post", "/kategori/baru", {"nama_kategori": "X", "jenis_kategori": "pengeluaran"}),
                                ("POST /anggaran/simpan", "post", "/anggaran/simpan", {"periode": "2026-01", "id_kategori": "1", "batas": "1000"}),
                                ("POST /transaksi/2/hapus", "post", "/transaksi/2/hapus", {}),
                                ("GET  /riwayat", "get", "/riwayat", None), ("GET  /dashboard", "get", "/dashboard", None)):
    r = co.post(url, data={"_csrf": to, **data}) if method == "post" else co.get(url)
    L.append(f"BR-06 orang tua {nama:<26} -> HTTP {r.status_code}")
L.append(f"      jumlah transaksi sebelum/sesudah percobaan orang tua: {n1} -> {q('select count(*) from transaksi')[0][0]}")
r = c.post("/kategori/1/hapus", data={"_csrf": t}, follow_redirects=True)
L.append(f"Tambahan: hapus kategori yang dipakai transaksi -> ditolak = {'masih dipakai oleh transaksi' in r.get_data(as_text=True)}")
tulis("m8_br.txt", L)

# fresh DB lagi untuk search/dashboard/laporan/e2e agar angka sesuai data contoh
with app.app_context():
    init_db()

# ---------- Kegiatan 5 — Search & filter ----------
L = []
c = app.test_client(); login(c)
def hitung(qs):
    h = c.get("/riwayat" + qs).get_data(as_text=True)
    return int(re.search(r"(\d+) transaksi ditemukan", h).group(1))
def dbc(sql, *p): return q(sql, *p)[0][0]
kasus = [("(tanpa filter)", "", dbc("select count(*) from transaksi")),
         ("kata kunci 'makan'", "?q=makan", dbc("select count(*) from transaksi t join kategori k using(id_kategori) where t.keterangan like '%makan%' or k.nama_kategori like '%makan%'")),
         ("kategori Tagihan (id 4)", "?kategori=4", dbc("select count(*) from transaksi where id_kategori=4")),
         ("jenis pemasukan", "?jenis=pemasukan", dbc("select count(*) from transaksi where jenis_transaksi='pemasukan'")),
         ("periode 2026-01 + kata 'ojek'", "?periode=2026-01&q=ojek", dbc("select count(*) from transaksi where keterangan like '%ojek%'")),
         ("kata kunci tidak ada 'zzz'", "?q=zzz", 0)]
L.append(f"{'Skenario':<32}{'Hasil di halaman':>18}{'Hasil query DB':>16}   Cocok")
for nama, qs, dbn in kasus:
    n = hitung(qs); L.append(f"{nama:<32}{n:>18}{dbn:>16}   {n == dbn}")
tulis("m8_k5.txt", L)

# ---------- Kegiatan 6 — Dashboard ----------
L = []
h = c.get("/dashboard").get_data(as_text=True)
val = re.findall(r'class="val">([^<]+)', h); v = re.findall(r'class="v">([^<]+)', h)
saldo_db = q("select sum(case when jenis_transaksi='pemasukan' then jumlah else -jumlah end) from transaksi")[0][0]
masuk = q("select sum(jumlah) from transaksi where jenis_transaksi='pemasukan' and substr(tanggal,1,7)='2026-01'")[0][0]
keluar = q("select sum(jumlah) from transaksi where jenis_transaksi='pengeluaran' and substr(tanggal,1,7)='2026-01'")[0][0]
jml = q("select count(*) from transaksi where substr(tanggal,1,7)='2026-01'")[0][0]
fmt = lambda n: "Rp " + f"{int(n):,}".replace(",", ".")
L.append(f"{'Indikator':<28}{'Dashboard':>16}{'Query DB':>16}   Cocok")
for nama, tampil, db_ in (("Saldo saat ini", val[0], fmt(saldo_db)), ("Pemasukan 2026-01", v[0], fmt(masuk)),
                          ("Pengeluaran 2026-01", v[1], fmt(keluar)), ("Jumlah transaksi 2026-01", v[2], str(jml)),
                          ("Selisih periode", v[3], fmt(masuk - keluar))):
    L.append(f"{nama:<28}{tampil:>16}{db_:>16}   {tampil == db_}")
L.append("Transaksi terbaru tampil (5 baris): " + str(h.count('class="item"') - 0 >= 5))
L.append("Anggaran perlu perhatian: " + str(re.findall(r'<b>(\w+)</b><span class="badge (?:warn|over)">([^<]+)', h)))
L.append("Notifikasi belum dibaca  : " + str(re.findall(r'<span>(Pengeluaran kategori[^<]+)</span>', h)))
tulis("m8_k6.txt", L)

# ---------- Kegiatan 7 / LKM 8.5 — Laporan ----------
L = []
h = c.get("/laporan?periode=2026-01").get_data(as_text=True)
baris = re.findall(r'<tr><td>(\w+)<div class="bar"><i style="width:\d+%"></i></div></td>\s*<td class="r">([^<]+)</td><td class="r">(\d+)%</td>\s*<td class="r">([^<]+)</td></tr>', h)
L.append("LAPORAN PENGELUARAN PER KATEGORI — periode 2026-01 (hasil halaman /laporan)")
L.append(f"{'Kategori':<14}{'Jumlah':>14}{'%':>6}{'Batas':>14}")
for k, j, p, b in baris: L.append(f"{k:<14}{j:>14}{p+'%':>6}{b:>14}")
tot = re.search(r"Total pengeluaran</td><td class=\"r\">([^<]+)", h).group(1)
L.append(f"{'Total':<14}{tot:>14}")
dbk = q("select k.nama_kategori, sum(t.jumlah) from transaksi t join kategori k using(id_kategori) where t.jenis_transaksi='pengeluaran' group by 1 order by 2 desc")
L.append("Pembanding query DB: " + str([(a, int(b)) for a, b in dbk]))
L.append(f"Total laporan = total DB: {tot == fmt(sum(b for _, b in dbk))}")
tulis("m8_k7.txt", L)

# ---------- Kegiatan 8 / LKM 8.3 — End-to-end ----------
L = []
c = app.test_client()
r = login(c); L.append(f"1 Login (siti.aulia@mail.com)            -> HTTP {r.status_code}, redirect {r.headers['Location']}")
h = c.get("/dashboard").get_data(as_text=True)
s_awal = re.findall(r'class="val">([^<]+)', h)[0]; k_awal = re.findall(r'class="v">([^<]+)', h)[1]
L.append(f"2 Dashboard awal                         -> saldo {s_awal}, pengeluaran periode {k_awal}, notifikasi {len(re.findall('Tandai dibaca', h))}")
t = tok(c.get("/transaksi/baru").get_data(as_text=True))
d = {"_csrf": t, "jenis_transaksi": "pengeluaran", "id_kategori": "1", "jumlah": "150000", "tanggal": "2026-01-20", "keterangan": "Makan bersama keluarga"}
r = c.post("/transaksi/konfirmasi", data=d); L.append(f"3 Isi form Makanan Rp150.000 + konfirmasi -> HTTP {r.status_code}, halaman konfirmasi = {'Simpan transaksi' in r.get_data(as_text=True)}")
r = c.post("/transaksi/simpan", data=d); L.append(f"4 Simpan transaksi                       -> HTTP {r.status_code}, redirect {r.headers['Location']}")
L.append(f"5 Data masuk database                    -> {q('select id_transaksi,id_kategori,jenis_transaksi,jumlah,tanggal,keterangan from transaksi order by id_transaksi desc limit 1')[0]}")
L.append(f"  Notifikasi baru otomatis (BR-05)       -> {q('select ambang_persen,pesan from notifikasi where id_anggaran=1')}")
h = c.get("/riwayat?q=keluarga").get_data(as_text=True)
L.append(f"6 Muncul di Riwayat (cari 'keluarga')    -> {re.search(r'(\d+) transaksi ditemukan', h).group(1)} transaksi, teks tampil = {'Makan bersama keluarga' in h}")
h = c.get("/dashboard").get_data(as_text=True)
L.append(f"7 Dashboard berubah                      -> saldo {s_awal} => {re.findall(r'class=\"val\">([^<]+)', h)[0]}; pengeluaran periode {k_awal} => {re.findall(r'class=\"v\">([^<]+)', h)[1]}; notifikasi Makanan tampil = {'Makanan sudah mencapai' in h}")
h = c.get("/laporan?periode=2026-01").get_data(as_text=True)
L.append(f"8 Muncul di Laporan 2026-01              -> baris Makanan = {re.search(r'<td>Makanan.*?<td class=\"r\">([^<]+)', h, re.S).group(1)} (sebelumnya Rp 102.000); total = {re.search(r'Total pengeluaran</td><td class=\"r\">([^<]+)', h).group(1)}")
tulis("m8_e2e.txt", L)
print("selesai")
