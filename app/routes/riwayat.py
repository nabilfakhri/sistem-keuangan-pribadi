"""Riwayat transaksi — UC-06 Melihat Riwayat Transaksi."""
from flask import Blueprint, g, render_template

from ..db import get_db
from ..models import transaksi as m_transaksi
from ..security import role_required

bp = Blueprint("riwayat", __name__, url_prefix="/riwayat")


@bp.route("")
@role_required("pengguna")
def index():
    daftar = m_transaksi.daftar(get_db(), g.user["id_pengguna"])
    return render_template("riwayat.html", daftar=daftar)
