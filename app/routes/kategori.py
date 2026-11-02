"""CRUD kategori — UC-04 Mengelola Kategori (FR-04). Modul master pertama."""
from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from ..db import get_db
from ..models import kategori as model
from ..security import role_required

bp = Blueprint("kategori", __name__, url_prefix="/kategori")
JENIS = ("pemasukan", "pengeluaran")


def _validasi(db, id_pengguna, form, kecuali_id=None):
    errors = {}
    nama = form.get("nama_kategori", "").strip()
    jenis = form.get("jenis_kategori", "")
    if not nama:
        errors["nama_kategori"] = "Nama kategori wajib diisi."          # required
    elif len(nama) > 50:
        errors["nama_kategori"] = "Nama kategori maksimal 50 karakter."  # range
    elif model.nama_sudah_ada(db, id_pengguna, nama, kecuali_id):
        errors["nama_kategori"] = "Nama kategori sudah digunakan."       # duplicate
    if jenis not in JENIS:
        errors["jenis_kategori"] = "Pilih jenis kategori."
    return errors, {"nama_kategori": nama, "jenis_kategori": jenis}


@bp.route("")
@role_required("pengguna")
def index():
    return render_template("kategori/index.html", daftar=model.daftar(get_db(), g.user["id_pengguna"]))


@bp.route("/baru", methods=["GET", "POST"])
@role_required("pengguna")
def baru():
    db = get_db()
    if request.method == "POST":
        errors, data = _validasi(db, g.user["id_pengguna"], request.form)
        if not errors:
            model.tambah(db, g.user["id_pengguna"], data["nama_kategori"], data["jenis_kategori"])
            flash("Kategori berhasil disimpan.", "ok")
            return redirect(url_for("kategori.index"))
        return render_template("kategori/form.html", judul="Kategori baru", errors=errors, data=data)
    return render_template("kategori/form.html", judul="Kategori baru", errors={}, data={"jenis_kategori": "pengeluaran"})


@bp.route("/<int:id_kategori>/ubah", methods=["GET", "POST"])
@role_required("pengguna")
def ubah(id_kategori):
    db = get_db()
    k = model.ambil(db, id_kategori, g.user["id_pengguna"])
    if k is None:
        abort(404)
    if request.method == "POST":
        errors, data = _validasi(db, g.user["id_pengguna"], request.form, kecuali_id=id_kategori)
        if not errors:
            model.ubah(db, id_kategori, data["nama_kategori"], data["jenis_kategori"])
            flash("Kategori berhasil diperbarui.", "ok")
            return redirect(url_for("kategori.index"))
        return render_template("kategori/form.html", judul="Ubah kategori", errors=errors, data=data)
    return render_template("kategori/form.html", judul="Ubah kategori", errors={}, data=dict(k))


@bp.route("/<int:id_kategori>/hapus", methods=["POST"])
@role_required("pengguna")
def hapus(id_kategori):
    db = get_db()
    k = model.ambil(db, id_kategori, g.user["id_pengguna"])
    if k is None:
        abort(404)
    if model.jumlah_dipakai(db, id_kategori) > 0:
        flash("Kategori tidak dapat dihapus karena masih dipakai oleh transaksi.", "error")
    else:
        model.hapus(db, id_kategori)
        flash("Kategori berhasil dihapus.", "ok")
    return redirect(url_for("kategori.index"))
