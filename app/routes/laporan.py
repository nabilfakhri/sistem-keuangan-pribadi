from flask import Blueprint, g, render_template, request

from ..db import get_db
from ..security import role_required
from ..services import anggaran as s_anggaran
from ..services import laporan as s_laporan
from ..services import ringkasan

bp = Blueprint("laporan", __name__, url_prefix="/laporan")


@bp.route("")
@role_required("pengguna")
def index():
    db, uid = get_db(), g.user["id_pengguna"]
    periode = request.args.get("periode") or s_anggaran.periode_acuan(db, uid)
    baris, total_keluar = s_laporan.pengeluaran_per_kategori(db, uid, periode)
    t = ringkasan.total_per_jenis(db, uid, periode)
    return render_template("laporan.html", periode=periode, periode_list=s_anggaran.daftar_periode(db, uid),
                           baris=baris, total_keluar=total_keluar, total=t)
