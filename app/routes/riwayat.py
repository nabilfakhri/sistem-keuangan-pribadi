"""Riwayat transaksi — UC-06 Melihat Riwayat Transaksi."""
from flask import Blueprint, g, render_template, request

from ..db import get_db
from ..models import kategori as m_kategori
from ..models import transaksi as m_transaksi
from ..security import role_required

bp = Blueprint("riwayat", __name__, url_prefix="/riwayat")


@bp.route("")
@role_required("pengguna")
def index():
    db, uid = get_db(), g.user["id_pengguna"]
    f = {k: request.args.get(k, "").strip() for k in ("q", "kategori", "periode", "jenis")}
    daftar = m_transaksi.daftar(db, uid, f["q"], f["kategori"], f["periode"], f["jenis"])
    return render_template("riwayat.html", daftar=daftar, f=f, kategori=m_kategori.daftar(db, uid),
                           periode_list=m_transaksi.daftar_periode(db, uid))
