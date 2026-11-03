"""Core module — UC-01 Mencatat Transaksi (FR-01).
Alur: Input (form) -> Validation -> Konfirmasi -> Processing -> Database -> Output (halaman sukses)."""
import re
import sqlite3
from datetime import date

from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from ..db import get_db
from ..models import kategori as m_kategori
from ..models import transaksi as m_transaksi
from ..services import anggaran as s_anggaran
from ..services import ringkasan
from ..security import role_required
from ..utils import JUMLAH_MAKS, PESAN_MAKS, parse_jumlah

bp = Blueprint("transaksi", __name__, url_prefix="/transaksi")


def _tanggal_valid(teks):
    """Hanya format TTTT-BB-HH dan tanggal kalender yang benar (mis. 2026-02-30 ditolak)."""
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", teks):
        return False
    try:
        date.fromisoformat(teks)
    except ValueError:
        return False
    return True


def validasi(db, id_pengguna, form):
    """Validasi sisi server. Mengembalikan (errors, data_bersih, kategori)."""
    errors = {}
    jenis = form.get("jenis_transaksi", "").strip()
    if jenis not in ("pemasukan", "pengeluaran"):
        errors["jenis_transaksi"] = "Pilih jenis transaksi."

    id_kategori = form.get("id_kategori", "").strip()
    kat = None
    if not id_kategori:                                             # BR-01
        errors["id_kategori"] = "Kategori wajib dipilih."
    else:
        kat = db.execute("SELECT * FROM kategori WHERE id_kategori = ? AND id_pengguna = ?",
                         (id_kategori, id_pengguna)).fetchone()
        if kat is None:
            errors["id_kategori"] = "Kategori tidak ditemukan."
        elif jenis in ("pemasukan", "pengeluaran") and kat["jenis_kategori"] != jenis:
            errors["id_kategori"] = "Kategori tidak sesuai dengan jenis transaksi."

    jumlah = parse_jumlah(form.get("jumlah", ""))
    if jumlah is None:
        errors["jumlah"] = "Jumlah harus berupa angka."
    elif jumlah <= 0:                                               # BR-02
        errors["jumlah"] = "Jumlah harus lebih besar dari 0."
    elif jumlah > JUMLAH_MAKS:
        errors["jumlah"] = PESAN_MAKS

    tanggal = form.get("tanggal", "").strip()
    if not tanggal:
        errors["tanggal"] = "Tanggal wajib diisi."
    elif not _tanggal_valid(tanggal):
        errors["tanggal"] = "Tanggal tidak valid. Gunakan format TTTT-BB-HH."
    elif date.fromisoformat(tanggal) > date.today():                # BR-03
        errors["tanggal"] = "Tanggal tidak boleh di masa depan."

    keterangan = form.get("keterangan", "").strip()
    if len(keterangan) > 255:
        errors["keterangan"] = "Keterangan maksimal 255 karakter."

    data = {"jenis_transaksi": jenis, "id_kategori": id_kategori, "jumlah": form.get("jumlah", "").strip(),
            "tanggal": tanggal, "keterangan": keterangan}
    return errors, data, kat, jumlah


def _form(db, errors, data, aksi=None, judul="Transaksi baru", tombol="Lanjut ke konfirmasi", batal=None):
    return render_template("transaksi/form.html", errors=errors, data=data,
                           kategori=m_kategori.daftar(db, g.user["id_pengguna"]),
                           hari_ini=date.today().isoformat(),
                           aksi=aksi or url_for("transaksi.konfirmasi"), judul=judul, tombol=tombol,
                           batal=batal or url_for("dashboard.index"))


@bp.route("/baru")
@role_required("pengguna")
def baru():
    data = {"jenis_transaksi": "pengeluaran", "tanggal": date.today().isoformat()}
    return _form(get_db(), {}, data)


def _gagal_database():
    """UC-01 Exception: koneksi database bermasalah. Data form dipertahankan agar tidak perlu mengetik ulang."""
    return render_template("transaksi/gagal.html", data=request.form), 503


@bp.route("/konfirmasi", methods=["POST"])
@role_required("pengguna")
def konfirmasi():
    try:
        return _konfirmasi()
    except sqlite3.Error:
        return _gagal_database()


def _konfirmasi():
    db = get_db()
    errors, data, kat, _ = validasi(db, g.user["id_pengguna"], request.form)
    if errors:
        return _form(db, errors, data)          # form diisi ulang, data tidak hilang
    return render_template("transaksi/konfirmasi.html", data=data, kat=kat)


@bp.route("/simpan", methods=["POST"])
@role_required("pengguna")
def simpan():
    try:
        return _simpan()
    except sqlite3.Error:
        return _gagal_database()


def _simpan():
    db = get_db()
    errors, data, kat, jumlah = validasi(db, g.user["id_pengguna"], request.form)
    if errors:                                   # validasi ulang di server sebelum menyimpan
        return _form(db, errors, data)
    id_baru = m_transaksi.tambah(db, g.user["id_pengguna"], kat["id_kategori"], data["jenis_transaksi"],
                                 jumlah, data["tanggal"], data["keterangan"])
    if data["jenis_transaksi"] == "pengeluaran":     # UC-01 alternative flow: cek batas anggaran (UC-09)
        s_anggaran.evaluasi_notifikasi(db, g.user["id_pengguna"], kat["id_kategori"], data["tanggal"][:7])
    return redirect(url_for("transaksi.sukses", id_transaksi=id_baru))


@bp.route("/sukses/<int:id_transaksi>")
@role_required("pengguna")
def sukses(id_transaksi):
    db = get_db()
    t = m_transaksi.ambil(db, id_transaksi, g.user["id_pengguna"])
    if t is None:
        abort(404)
    return render_template("transaksi/sukses.html", t=t, saldo=ringkasan.saldo(db, g.user["id_pengguna"]))


@bp.route("/<int:id_transaksi>/ubah", methods=["GET", "POST"])
@role_required("pengguna")
def ubah(id_transaksi):
    db = get_db()
    t = m_transaksi.ambil(db, id_transaksi, g.user["id_pengguna"])
    if t is None:
        abort(404)
    kw = dict(aksi=url_for("transaksi.ubah", id_transaksi=id_transaksi), judul="Ubah transaksi",
              tombol="Simpan perubahan", batal=url_for("riwayat.index"))
    if request.method == "POST":
        errors, data, kat, jumlah = validasi(db, g.user["id_pengguna"], request.form)
        if errors:
            return _form(db, errors, data, **kw)
        m_transaksi.ubah(db, id_transaksi, kat["id_kategori"], data["jenis_transaksi"], jumlah,
                         data["tanggal"], data["keterangan"])
        if data["jenis_transaksi"] == "pengeluaran":
            s_anggaran.evaluasi_notifikasi(db, g.user["id_pengguna"], kat["id_kategori"], data["tanggal"][:7])
        flash("Transaksi berhasil diperbarui.", "ok")
        return redirect(url_for("riwayat.index"))
    data = {"jenis_transaksi": t["jenis_transaksi"], "id_kategori": t["id_kategori"],
            "jumlah": str(t["jumlah"]), "tanggal": t["tanggal"], "keterangan": t["keterangan"] or ""}
    return _form(db, {}, data, **kw)


@bp.route("/<int:id_transaksi>/hapus", methods=["POST"])
@role_required("pengguna")
def hapus(id_transaksi):
    db = get_db()
    t = m_transaksi.ambil(db, id_transaksi, g.user["id_pengguna"])
    if t is None:
        abort(404)
    m_transaksi.hapus(db, id_transaksi)
    flash("Transaksi berhasil dihapus.", "ok")
    return redirect(url_for("riwayat.index"))
