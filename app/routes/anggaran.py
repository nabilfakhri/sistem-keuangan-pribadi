"""Anggaran — UC-08 Mengatur Batas Anggaran dan UC-09 Menerima Notifikasi Anggaran."""
from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from ..db import get_db
from ..models import kategori as m_kategori
from ..models import notifikasi as m_notif
from ..security import role_required
from ..services import anggaran as s_anggaran
from ..utils import JUMLAH_MAKS, PESAN_MAKS, parse_jumlah

bp = Blueprint("anggaran", __name__, url_prefix="/anggaran")


def _halaman(db, periode, errors=None, data=None):
    uid = g.user["id_pengguna"]
    kat = [k for k in m_kategori.daftar(db, uid) if k["jenis_kategori"] == "pengeluaran"]
    return render_template("anggaran/index.html", periode=periode, periode_list=s_anggaran.daftar_periode(db, uid),
                           status=s_anggaran.status_anggaran(db, uid, periode), kategori=kat,
                           errors=errors or {}, data=data or {})


@bp.route("")
@role_required("pengguna")
def index():
    db = get_db()
    periode = request.args.get("periode") or s_anggaran.periode_acuan(db, g.user["id_pengguna"])
    return _halaman(db, periode)


@bp.route("/simpan", methods=["POST"])
@role_required("pengguna")
def simpan():
    db, uid = get_db(), g.user["id_pengguna"]
    periode = request.form.get("periode", "")
    id_kategori = request.form.get("id_kategori", "").strip()
    errors = {}
    kat = None
    if not id_kategori:
        errors["id_kategori"] = "Kategori wajib dipilih."
    else:
        kat = m_kategori.ambil(db, id_kategori, uid)
        if kat is None or kat["jenis_kategori"] != "pengeluaran":
            errors["id_kategori"] = "Pilih kategori pengeluaran yang valid."
    batas = parse_jumlah(request.form.get("batas", ""))
    if batas is None:
        errors["batas"] = "Batas anggaran harus berupa angka."
    elif batas <= 0:
        errors["batas"] = "Batas anggaran harus lebih besar dari 0."
    elif batas > JUMLAH_MAKS:
        errors["batas"] = PESAN_MAKS
    if len(periode) != 7 or periode[4] != "-":
        errors["periode"] = "Periode tidak valid."
    if errors:
        return _halaman(db, periode or s_anggaran.periode_acuan(db, uid), errors, request.form)
    s_anggaran.simpan_batas(db, uid, kat["id_kategori"], periode, batas)
    s_anggaran.evaluasi_notifikasi(db, uid, kat["id_kategori"], periode)
    return render_template("anggaran/sukses.html", periode=periode, kat=kat)


@bp.route("/notifikasi/<int:id_notifikasi>/baca", methods=["POST"])
@role_required("pengguna")
def baca(id_notifikasi):
    if m_notif.tandai_dibaca(get_db(), id_notifikasi, g.user["id_pengguna"]) == 0:
        abort(404)
    return redirect(request.referrer or url_for("dashboard.index"))
