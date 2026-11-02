"""Core module — UC-01 Mencatat Transaksi (FR-01).
Alur: Input (form) -> Validation -> Konfirmasi -> Processing -> Database -> Output (halaman sukses)."""
from datetime import date

from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from ..db import get_db
from ..models import kategori as m_kategori
from ..models import transaksi as m_transaksi
from ..services import ringkasan
from ..security import role_required
from ..utils import parse_jumlah

bp = Blueprint("transaksi", __name__, url_prefix="/transaksi")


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

    tanggal = form.get("tanggal", "").strip()
    if not tanggal:
        errors["tanggal"] = "Tanggal wajib diisi."
    elif tanggal > date.today().isoformat():                        # BR-03
        errors["tanggal"] = "Tanggal tidak boleh di masa depan."

    keterangan = form.get("keterangan", "").strip()
    if len(keterangan) > 255:
        errors["keterangan"] = "Keterangan maksimal 255 karakter."

    data = {"jenis_transaksi": jenis, "id_kategori": id_kategori, "jumlah": form.get("jumlah", "").strip(),
            "tanggal": tanggal, "keterangan": keterangan}
    return errors, data, kat, jumlah


def _form(db, errors, data):
    return render_template("transaksi/form.html", errors=errors, data=data,
                           kategori=m_kategori.daftar(db, g.user["id_pengguna"]),
                           hari_ini=date.today().isoformat())


@bp.route("/baru")
@role_required("pengguna")
def baru():
    data = {"jenis_transaksi": "pengeluaran", "tanggal": date.today().isoformat()}
    return _form(get_db(), {}, data)


@bp.route("/konfirmasi", methods=["POST"])
@role_required("pengguna")
def konfirmasi():
    db = get_db()
    errors, data, kat, _ = validasi(db, g.user["id_pengguna"], request.form)
    if errors:
        return _form(db, errors, data)          # form diisi ulang, data tidak hilang
    return render_template("transaksi/konfirmasi.html", data=data, kat=kat)


@bp.route("/simpan", methods=["POST"])
@role_required("pengguna")
def simpan():
    db = get_db()
    errors, data, kat, jumlah = validasi(db, g.user["id_pengguna"], request.form)
    if errors:                                   # validasi ulang di server sebelum menyimpan
        return _form(db, errors, data)
    id_baru = m_transaksi.tambah(db, g.user["id_pengguna"], kat["id_kategori"], data["jenis_transaksi"],
                                 jumlah, data["tanggal"], data["keterangan"])
    return redirect(url_for("transaksi.sukses", id_transaksi=id_baru))


@bp.route("/sukses/<int:id_transaksi>")
@role_required("pengguna")
def sukses(id_transaksi):
    db = get_db()
    t = m_transaksi.ambil(db, id_transaksi, g.user["id_pengguna"])
    if t is None:
        abort(404)
    return render_template("transaksi/sukses.html", t=t, saldo=ringkasan.saldo(db, g.user["id_pengguna"]))
