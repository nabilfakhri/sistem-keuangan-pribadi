from flask import Blueprint, g, render_template

from ..security import role_required

bp = Blueprint("dashboard", __name__)


@bp.route("/dashboard")
@role_required("pengguna")
def index():
    return render_template("dashboard.html")
