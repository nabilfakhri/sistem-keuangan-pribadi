from flask import Blueprint, render_template

from ..security import role_required

bp = Blueprint("orangtua", __name__)


@bp.route("/ringkasan")
@role_required("orang_tua")
def ringkasan():
    return render_template("ringkasan.html")
