"""Test suite Modul 9 (black box). Setiap TC memakai database baru dari seed (terisolasi).
Penggunaan: python tests/test_modul9.py <label> <folder_output>"""
import json, os, re, sys, tempfile, threading
from datetime import date, timedelta
from decimal import Decimal

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from app import create_app
from app.db import get_db, init_db

HARI = date.today().isoformat()
BESOK = (date.today() + timedelta(days=1)).isoformat()
tok = lambda h: re.search(r'name="_csrf" value="([^"]+)"', h).group(1)
errs = lambda r: re.findall(r'class="err">([^<]+)<', r.get_data(as_text=True))
rp = lambda n: "Rp " + f"{int(n):,}".replace(",", ".")


class Env:
    def __init__(self, login=True):
        self.dir = tempfile.mkdtemp()
        self.db = os.path.join(self.dir, "uji.db")
        self.app = create_app({"TESTING": True, "PROPAGATE_EXCEPTIONS": False, "DATABASE": self.db})
        with self.app.app_context():
            init_db()
        self.c = self.app.test_client()
        if login:
            self.login()

    def login(self, email="siti.aulia@mail.com", sandi="siti12345", peran="pengguna"):
        t = tok(self.c.get("/login").get_data(as_text=True))
        return self.c.post("/login", data={"_csrf": t, "peran": peran, "email": email, "password": sandi})

    def csrf(self, url="/transaksi/baru"):
        return tok(self.c.get(url).get_data(as_text=True))

    def q(self, sql, *p):
        with self.app.app_context():
            return [tuple(r) for r in get_db().execute(sql, p).fetchall()]

    def n(self, tabel):
        return self.q(f"select count(*) from {tabel}")[0][0]

    def trx(self, kat="1", jumlah="10000", tgl=None, jenis="pengeluaran", ket="uji", path="/transaksi/simpan"):
        return self.c.post(path, data={"_csrf": self.csrf(), "jenis_transaksi": jenis, "id_kategori": kat,
                                       "jumlah": jumlah, "tanggal": tgl or HARI, "keterangan": ket})

    def kat(self, nama, jenis="pengeluaran", path="/kategori/baru"):
        return self.c.post(path, data={"_csrf": self.csrf("/kategori/baru"), "nama_kategori": nama, "jenis_kategori": jenis})

    def batas(self, kat, batas, periode="2026-01"):
        return self.c.post("/anggaran/simpan", data={"_csrf": self.csrf("/anggaran"), "periode": periode,
                                                      "id_kategori": kat, "batas": batas})


HASIL = []
def tc(id_, ts, jenis, input_, expected):
    def deco(fn):
        def run():
            try:
                actual, ok = fn()
            except Exception as e:                      # error tak terduga = FAIL
                actual, ok = f"Exception {type(e).__name__}: {e}", False
            HASIL.append({"id": id_, "ts": ts, "jenis": jenis, "input": input_, "expected": expected,
                          "actual": actual, "status": "PASS" if ok else "FAIL"})
        run.id = id_
        RUNNERS.append(run)
        return fn
    return deco
RUNNERS = []

# ---------------- TS-01 Login & akses ----------------
@tc("TC-01", "TS-01", "Positive", "Email siti.aulia@mail.com + password benar", "Login berhasil, diarahkan ke /dashboard")
def _():
    E = Env(login=False); r = E.login()
    return f"HTTP {r.status_code}, redirect {r.headers.get('Location')}", r.status_code == 302 and r.headers["Location"] == "/dashboard"

@tc("TC-02", "TS-01", "Negative", "Email benar + password salah", "Login ditolak, pesan kesalahan tampil, tidak masuk dashboard")
def _():
    E = Env(login=False); r = E.login(sandi="salah"); r2 = E.c.get("/dashboard")
    ok = r.status_code == 200 and "Email atau kata sandi salah." in r.get_data(as_text=True) and r2.status_code == 302
    return f"HTTP {r.status_code}, pesan error tampil; /dashboard -> HTTP {r2.status_code}", ok

@tc("TC-03", "TS-01", "Negative", "Buka /dashboard tanpa login", "Diarahkan ke /login")
def _():
    E = Env(login=False); r = E.c.get("/dashboard")
    return f"HTTP {r.status_code}, redirect {r.headers.get('Location')}", r.status_code == 302 and r.headers["Location"] == "/login"

# ---------------- TS-02 Kelola kategori ----------------
@tc("TC-04", "TS-02", "Positive", "Tambah kategori 'Pendidikan' (pengeluaran)", "Kategori tersimpan; jumlah kategori 5 -> 6")
def _():
    E = Env(); a = E.n("kategori"); r = E.kat("Pendidikan"); b = E.n("kategori")
    return f"HTTP {r.status_code}; kategori {a} -> {b}", b == a + 1

@tc("TC-05", "TS-02", "Negative", "Tambah kategori 'Makanan' (sudah ada)", "Ditolak: nama sudah digunakan")
def _():
    E = Env(); a = E.n("kategori"); r = E.kat("Makanan"); b = E.n("kategori")
    return f"HTTP {r.status_code}; pesan {errs(r)}; kategori {a} -> {b}", b == a and bool(errs(r))

@tc("TC-06", "TS-02", "Negative", "Tambah kategori 'makanan' (huruf kecil, nama sama dengan 'Makanan')", "Ditolak: nama sudah digunakan (tidak membedakan huruf besar/kecil)")
def _():
    E = Env(); a = E.n("kategori"); r = E.kat("makanan"); b = E.n("kategori")
    return (f"HTTP {r.status_code}; kategori {a} -> {b}; " + ("ditolak: " + str(errs(r)) if b == a else "DITERIMA, kini ada 'Makanan' dan 'makanan'")), b == a

@tc("TC-07", "TS-02", "Negative", "Hapus kategori 'Makanan' yang dipakai 4 transaksi", "Ditolak dengan pesan; kategori dan transaksi tetap ada")
def _():
    E = Env(); r = E.c.post("/kategori/1/hapus", data={"_csrf": E.csrf("/kategori")}, follow_redirects=True)
    ok = "masih dipakai oleh transaksi" in r.get_data(as_text=True) and E.n("kategori") == 5 and E.n("transaksi") == 10
    return f"pesan penolakan tampil; kategori={E.n('kategori')}, transaksi={E.n('transaksi')}", ok

@tc("TC-08", "TS-02", "Boundary", "Nama kategori tepat 50 karakter", "Diterima")
def _():
    E = Env(); a = E.n("kategori"); r = E.kat("k" * 50); b = E.n("kategori")
    return f"HTTP {r.status_code}; kategori {a} -> {b}", b == a + 1

@tc("TC-09", "TS-02", "Boundary", "Nama kategori 51 karakter", "Ditolak: maksimal 50 karakter")
def _():
    E = Env(); a = E.n("kategori"); r = E.kat("k" * 51); b = E.n("kategori")
    return f"HTTP {r.status_code}; pesan {errs(r)}; kategori {a} -> {b}", b == a and bool(errs(r))

# ---------------- TS-03 Mencatat transaksi (UC-01) ----------------
@tc("TC-10", "TS-03", "Positive", "Pengeluaran Makanan 28000, tanggal hari ini", "Tersimpan; saldo 2.596.000 -> 2.568.000")
def _():
    E = Env(); r = E.trx(jumlah="28000")
    s = E.q("select sum(case when jenis_transaksi='pemasukan' then jumlah else -jumlah end) from transaksi")[0][0]
    return f"HTTP {r.status_code}; transaksi {E.n('transaksi')}; saldo {rp(s)}", E.n("transaksi") == 11 and s == 2568000

@tc("TC-11", "TS-03", "Positive", "Jumlah ditulis dengan pemisah ribuan: '28.000'", "Tersimpan sebagai 28000 (bukan 28)")
def _():
    E = Env(); r = E.trx(jumlah="28.000")
    row = E.q("select jumlah from transaksi order by id_transaksi desc limit 1")[0][0]
    return f"HTTP {r.status_code}; jumlah tersimpan = {row:g}" + (" (salah: bernilai Rp 28)" if row != 28000 else ""), E.n("transaksi") == 11 and row == 28000

@tc("TC-12", "TS-03", "Negative", "Kategori tidak dipilih (BR-01)", "Ditolak: kategori wajib dipilih")
def _():
    E = Env(); r = E.trx(kat=""); return f"pesan {errs(r)}; transaksi {E.n('transaksi')}", "Kategori wajib dipilih." in errs(r) and E.n("transaksi") == 10

@tc("TC-13", "TS-03", "Boundary", "Jumlah = 0 (BR-02)", "Ditolak: harus lebih besar dari 0")
def _():
    E = Env(); r = E.trx(jumlah="0"); return f"pesan {errs(r)}; transaksi {E.n('transaksi')}", bool(errs(r)) and E.n("transaksi") == 10

@tc("TC-14", "TS-03", "Boundary", "Jumlah = 0.01 (nilai terkecil yang sah)", "Diterima")
def _():
    E = Env(); r = E.trx(jumlah="0.01"); return f"HTTP {r.status_code}; transaksi {E.n('transaksi')}", E.n("transaksi") == 11

@tc("TC-15", "TS-03", "Boundary", "Tanggal = hari ini (BR-03)", "Diterima")
def _():
    E = Env(); r = E.trx(tgl=HARI); return f"HTTP {r.status_code}; transaksi {E.n('transaksi')}", E.n("transaksi") == 11

@tc("TC-16", "TS-03", "Boundary", "Tanggal = besok (BR-03)", "Ditolak: tidak boleh di masa depan")
def _():
    E = Env(); r = E.trx(tgl=BESOK); return f"pesan {errs(r)}; transaksi {E.n('transaksi')}", "Tanggal tidak boleh di masa depan." in errs(r) and E.n("transaksi") == 10

@tc("TC-17", "TS-03", "Negative", "Tanggal tidak valid '2026-02-30'", "Ditolak: tanggal tidak valid")
def _():
    E = Env(); r = E.trx(tgl="2026-02-30")
    t = E.q("select tanggal from transaksi order by id_transaksi desc limit 1")[0][0]
    return (f"pesan {errs(r)}; transaksi {E.n('transaksi')}" if E.n("transaksi") == 10 else f"DITERIMA dan tersimpan dengan tanggal '{t}'"), E.n("transaksi") == 10

@tc("TC-18", "TS-03", "Boundary", "Jumlah = 9999999999.99 (batas maksimum DECIMAL(12,2))", "Diterima")
def _():
    E = Env(); r = E.trx(jumlah="9999999999.99"); return f"HTTP {r.status_code}; transaksi {E.n('transaksi')}", E.n("transaksi") == 11

@tc("TC-19", "TS-03", "Boundary", "Jumlah = 10000000000 (melebihi DECIMAL(12,2))", "Ditolak: melebihi batas jumlah")
def _():
    E = Env(); r = E.trx(jumlah="10000000000")
    return (f"pesan {errs(r)}; transaksi {E.n('transaksi')}" if E.n("transaksi") == 10 else "DITERIMA dan tersimpan (melebihi kapasitas kolom DECIMAL(12,2))"), E.n("transaksi") == 10

@tc("TC-20", "TS-03", "Negative", "Jumlah berupa teks 'abc'", "Ditolak: harus berupa angka")
def _():
    E = Env(); r = E.trx(jumlah="abc"); return f"pesan {errs(r)}; transaksi {E.n('transaksi')}", "Jumlah harus berupa angka." in errs(r) and E.n("transaksi") == 10

@tc("TC-21", "TS-03", "Negative", "Jenis 'pemasukan' dengan kategori 'Makanan' (pengeluaran)", "Ditolak: kategori tidak sesuai jenis")
def _():
    E = Env(); r = E.trx(jenis="pemasukan", kat="1"); return f"pesan {errs(r)}; transaksi {E.n('transaksi')}", bool(errs(r)) and E.n("transaksi") == 10

@tc("TC-22", "TS-03", "Negative", "Simpan transaksi saat database tidak tersedia (UC-01 Exception)", "Pesan gagal simpan tampil (bukan error server); data form dipertahankan")
def _():
    E = Env(); t = E.csrf()
    os.rename(E.db, E.db + ".hilang")
    r = E.c.post("/transaksi/simpan", data={"_csrf": t, "jenis_transaksi": "pengeluaran", "id_kategori": "1",
                                            "jumlah": "28000", "tanggal": HARI, "keterangan": "uji"})
    h = r.get_data(as_text=True)
    ok = r.status_code != 500 and "gagal disimpan" in h
    return f"HTTP {r.status_code}; " + ("pesan gagal simpan tampil" if "gagal disimpan" in h else "halaman 'Internal Server Error' tanpa pesan yang jelas"), ok

# ---------------- TS-04 Anggaran & notifikasi (UC-08, UC-09) ----------------
@tc("TC-23", "TS-04", "Positive", "Set batas Hiburan 2026-01 = 60000 (sebelumnya 100000)", "Batas diperbarui, tidak membuat baris anggaran baru")
def _():
    E = Env(); a = E.n("anggaran"); r = E.batas("3", "60000"); b = E.n("anggaran")
    nilai = E.q("select batas_anggaran from anggaran where id_anggaran=3")[0][0]
    return f"HTTP {r.status_code}; anggaran {a} -> {b}; batas = {nilai:g}", a == b and nilai == 60000

@tc("TC-24", "TS-04", "Negative", "Set batas anggaran = 0", "Ditolak")
def _():
    E = Env(); r = E.batas("3", "0"); return f"pesan {errs(r)}", bool(errs(r)) and E.q("select batas_anggaran from anggaran where id_anggaran=3")[0][0] == 100000

@tc("TC-25", "TS-04", "Boundary", "Hiburan (batas 100000, terpakai 50000): +29999 (79,999%) lalu +1 (tepat 80%)", "79,999% tidak memicu notifikasi; 80% memicu notifikasi ambang 80")
def _():
    E = Env(); E.trx(kat="3", jumlah="29999", tgl="2026-01-20"); a = E.q("select ambang_persen from notifikasi where id_anggaran=3")
    E.trx(kat="3", jumlah="1", tgl="2026-01-20"); b = E.q("select ambang_persen from notifikasi where id_anggaran=3")
    return f"notifikasi Hiburan di 79,999%: {[x[0] for x in a]}; di 80%: {[x[0] for x in b]}", a == [] and b == [(80,)]

@tc("TC-26", "TS-04", "Positive", "Pemakaian melewati 80% lalu 100%, lalu transaksi lagi (BR-05)", "Masing-masing ambang hanya satu notifikasi")
def _():
    E = Env()
    for j in ("30000", "5000", "20000", "10000"): E.trx(kat="3", jumlah=j, tgl="2026-01-20")
    rows = E.q("select ambang_persen, count(*) from notifikasi where id_anggaran=3 group by 1 order by 1")
    return f"jumlah notifikasi per ambang: {rows}", rows == [(80, 1), (100, 1)]

# ---------------- TS-05 Dashboard & riwayat (UC-05, UC-06) ----------------
@tc("TC-27", "TS-05", "Positive", "Buka dashboard dengan data contoh", "Saldo, pemasukan, pengeluaran, jumlah transaksi sama dengan hasil query database")
def _():
    E = Env(); h = E.c.get("/dashboard").get_data(as_text=True)
    val = re.findall(r'class="val">([^<]+)', h)[0]; v = re.findall(r'class="v">([^<]+)', h)
    ok = val == "Rp 2.596.000" and v[:3] == ["Rp 3.000.000", "Rp 404.000", "10"]
    return f"saldo {val}; pemasukan {v[0]}; pengeluaran {v[1]}; transaksi {v[2]}", ok

@tc("TC-28", "TS-05", "Positive", "Catat Makanan 150000 (2026-01-20) lalu buka dashboard", "Saldo berkurang 150.000 dan pengeluaran periode bertambah")
def _():
    E = Env(); E.trx(kat="1", jumlah="150000", tgl="2026-01-20"); h = E.c.get("/dashboard").get_data(as_text=True)
    val = re.findall(r'class="val">([^<]+)', h)[0]; v = re.findall(r'class="v">([^<]+)', h)
    return f"saldo {val}; pengeluaran {v[1]}", val == "Rp 2.446.000" and v[1] == "Rp 554.000"

@tc("TC-29", "TS-05", "Positive", "Riwayat: filter kategori Tagihan + kata kunci 'listrik'", "Hanya 1 transaksi (Tagihan listrik) tampil")
def _():
    E = Env(); h = E.c.get("/riwayat?kategori=4&q=listrik").get_data(as_text=True)
    n = int(re.search(r"(\d+) transaksi ditemukan", h).group(1))
    return f"{n} transaksi ditemukan; 'Tagihan listrik' tampil = {'Tagihan listrik' in h}", n == 1 and "Tagihan listrik" in h

# ---------------- TS-06 Laporan (UC-07) ----------------
@tc("TC-30", "TS-06", "Positive", "Laporan periode 2026-01", "Total laporan = SUM pengeluaran di database (Rp 404.000)")
def _():
    E = Env(); h = E.c.get("/laporan?periode=2026-01").get_data(as_text=True)
    tot = re.search(r"Total pengeluaran</td><td class=\"r\">([^<]+)", h).group(1)
    return f"total laporan {tot}; SUM database {rp(E.q('select sum(jumlah) from transaksi where jenis_transaksi=\"pengeluaran\"')[0][0])}", tot == "Rp 404.000"

@tc("TC-31", "TS-06", "Positive", "Tampilan laporan pada layar ponsel 390 px", "Nominal rupiah pada tabel tidak terpecah menjadi dua baris")
def _():
    from playwright.sync_api import sync_playwright
    from werkzeug.serving import make_server
    E = Env(); srv = make_server("127.0.0.1", 5099, E.app); th = threading.Thread(target=srv.serve_forever, daemon=True); th.start()
    try:
        with sync_playwright() as pw:
            b = pw.chromium.launch(); pg = b.new_page(viewport={"width": 390, "height": 760})
            pg.goto("http://127.0.0.1:5099/login"); pg.fill("#email", "siti.aulia@mail.com"); pg.fill("#password", "siti12345"); pg.click("button.btn")
            pg.goto("http://127.0.0.1:5099/laporan?periode=2026-01")
            terpecah = pg.evaluate("""() => [...document.querySelectorAll('table.tbl td.r')].filter(td => {
                const r = document.createRange(); r.selectNodeContents(td); return r.getClientRects().length > 1; }).length""")
            b.close()
    finally:
        srv.shutdown()
    return f"{terpecah} sel nominal terpecah menjadi 2 baris", terpecah == 0

# ---------------- TS-07 Orang tua (UC-10, BR-06) ----------------
@tc("TC-32", "TS-07", "Negative", "Orang tua (Wawan) mencoba POST transaksi, kategori, anggaran, hapus", "Semua ditolak HTTP 403; data tidak berubah")
def _():
    E = Env(login=False); E.login("wawan@mail.com", "wawan12345", "orang_tua"); t = tok(E.c.get("/ringkasan").get_data(as_text=True))
    kode = [E.c.post(u, data={"_csrf": t, **d}).status_code for u, d in (
        ("/transaksi/simpan", {"jenis_transaksi": "pengeluaran", "id_kategori": "1", "jumlah": "1000", "tanggal": HARI}),
        ("/kategori/baru", {"nama_kategori": "X", "jenis_kategori": "pengeluaran"}),
        ("/anggaran/simpan", {"periode": "2026-01", "id_kategori": "1", "batas": "1000"}),
        ("/transaksi/2/hapus", {}))]
    return f"HTTP {kode}; transaksi {E.n('transaksi')}", kode == [403] * 4 and E.n("transaksi") == 10

@tc("TC-33", "TS-07", "Positive", "Orang tua buka /ringkasan (bulanan)", "Saldo Rp 2.596.000, pemasukan Rp 3.000.000, pengeluaran Rp 404.000")
def _():
    E = Env(login=False); E.login("wawan@mail.com", "wawan12345", "orang_tua"); h = E.c.get("/ringkasan").get_data(as_text=True)
    val = re.findall(r'class="val">([^<]+)', h)[0]; v = re.findall(r'class="v">([^<]+)', h)
    return f"saldo {val}; pemasukan {v[0]}; pengeluaran {v[1]}", (val, v[0], v[1]) == ("Rp 2.596.000", "Rp 3.000.000", "Rp 404.000")

# ---------------- TS-03/05/06 End-to-end & konsistensi ----------------
@tc("TC-34", "TS-03", "Positive", "End-to-end: login > catat Makanan 150000 (2026-01-20) > riwayat > dashboard > laporan", "Transaksi muncul di riwayat, saldo berubah, laporan Makanan menjadi Rp 252.000")
def _():
    E = Env(login=False); E.login(); E.trx(kat="1", jumlah="150000", tgl="2026-01-20", ket="e2e")
    r = "e2e" in E.c.get("/riwayat?q=e2e").get_data(as_text=True)
    d = re.findall(r'class="val">([^<]+)', E.c.get("/dashboard").get_data(as_text=True))[0]
    l = re.search(r'<td>Makanan.*?<td class="r">([^<]+)', E.c.get("/laporan?periode=2026-01").get_data(as_text=True), re.S).group(1)
    return f"riwayat={r}; saldo {d}; laporan Makanan {l}", r and d == "Rp 2.446.000" and l == "Rp 252.000"

@tc("TC-35", "TS-03", "Positive", "Konsistensi database setelah banyak operasi (transaksi, ubah, hapus, kategori)", "Tidak ada data yatim (foreign_key_check kosong) dan jenis_transaksi = jenis_kategori")
def _():
    E = Env(); E.trx(kat="1", jumlah="1000"); E.trx(kat="5", jenis="pemasukan", jumlah="2000")
    E.kat("Baru"); E.c.post("/transaksi/3/hapus", data={"_csrf": E.csrf("/riwayat")})
    with E.app.app_context():
        fk = get_db().execute("PRAGMA foreign_key_check").fetchall()
    bad = E.q("select count(*) from transaksi t join kategori k using(id_kategori) where t.jenis_transaksi <> k.jenis_kategori")[0][0]
    return f"foreign_key_check: {len(fk)} pelanggaran; jenis tidak konsisten: {bad}", len(fk) == 0 and bad == 0


if __name__ == "__main__":
    label = sys.argv[1] if len(sys.argv) > 1 else "uji"
    out = sys.argv[2] if len(sys.argv) > 2 else "."
    hanya = sys.argv[3].split(",") if len(sys.argv) > 3 else None
    for run in RUNNERS:
        if hanya is None or run.id in hanya: run()
    json.dump(HASIL, open(os.path.join(out, f"m9_{label}.json"), "w"), ensure_ascii=False, indent=1)
    p = sum(1 for h in HASIL if h["status"] == "PASS")
    for h in HASIL:
        print(f"{h['id']} [{h['jenis']:<8}] {h['status']}  {h['actual']}")
    print(f"\nTotal {len(HASIL)} | PASS {p} | FAIL {len(HASIL) - p}")
