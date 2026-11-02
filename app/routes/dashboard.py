"""Dashboard — UC-05 Melihat Saldo. Seluruh angka berasal dari database."""
from flask import Blueprint, g, render_template, request

from ..db import get_db
from ..models import notifikasi as m_notif
from ..models import transaksi as m_transaksi
from ..security import role_required
from ..services import anggaran as s_anggaran
from ..services import ringkasan

bp = Blueprint("dashboard", __name__)


@bp.route("/dashboard")
@role_required("pengguna")
def index():
    db, uid = get_db(), g.user["id_pengguna"]
    periode = request.args.get("periode") or s_anggaran.periode_acuan(db, uid)
    total_semua = ringkasan.total_per_jenis(db, uid)
    total_periode = ringkasan.total_per_jenis(db, uid, periode)
    jml = db.execute("SELECT COUNT(*) FROM transaksi WHERE id_pengguna = ? AND substr(tanggal,1,7) = ?",
                     (uid, periode)).fetchone()[0]
    perhatian = [s for s in s_anggaran.status_anggaran(db, uid, periode) if s["kelas"] != "ok"]
    return render_template("dashboard.html", periode=periode, periode_list=s_anggaran.daftar_periode(db, uid),
                           saldo=total_semua["saldo"], total=total_periode, jml=jml,
                           terbaru=m_transaksi.daftar(db, uid)[:5], perhatian=perhatian,
                           notif=m_notif.belum_dibaca(db, uid))
