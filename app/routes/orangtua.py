"""Akses Orang Tua (read-only) — UC-10 Melihat Ringkasan Keuangan Anak, BR-06."""
from flask import Blueprint, g, render_template, request

from ..db import get_db
from ..security import role_required
from ..services import orangtua as s_orangtua

bp = Blueprint("orangtua", __name__)


@bp.route("/ringkasan")
@role_required("orang_tua")
def ringkasan():
    db = get_db()
    mode = request.args.get("mode", "bulanan")
    if mode not in ("bulanan", "mingguan"):
        mode = "bulanan"
    anak = db.execute("SELECT nama FROM pengguna WHERE id_pengguna = ?", (g.user["id_pengguna"],)).fetchone()
    data = s_orangtua.ringkasan_anak(db, g.user["id_pengguna"], mode)
    return render_template("ringkasan.html", mode=mode, anak=anak, data=data)
