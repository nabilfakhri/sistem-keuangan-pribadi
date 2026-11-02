from flask import Blueprint, flash, g, redirect, render_template, request, session, url_for

from ..db import get_db
from ..models import akun
from ..security import login_required

bp = Blueprint("auth", __name__)


def _beranda(role):
    return url_for("dashboard.index") if role == "pengguna" else url_for("orangtua.ringkasan")


@bp.route("/login", methods=["GET", "POST"])
def login():
    if g.user:
        return redirect(_beranda(g.user["role"]))
    if request.method == "POST":
        peran = request.form.get("peran", "pengguna")
        email = request.form.get("email", "").strip()
        sandi = request.form.get("password", "")
        if peran not in ("pengguna", "orang_tua"):
            peran = "pengguna"
        if not email or not sandi:
            flash("Email dan kata sandi wajib diisi.", "error")
            return render_template("login.html", email=email, peran=peran)
        a = akun.verifikasi(get_db(), peran, email, sandi)
        if a is None:
            flash("Email atau kata sandi salah.", "error")
            return render_template("login.html", email=email, peran=peran)
        session.clear()
        session["user_id"] = a["id_pengguna"] if peran == "pengguna" else a["id_orang_tua"]
        session["role"] = peran
        session["nama"] = a["nama"]
        # id_pengguna = pemilik data keuangan (untuk orang tua: akun anak yang ditautkan)
        session["id_pengguna"] = a["id_pengguna"]
        return redirect(_beranda(peran))
    return render_template("login.html", email="", peran="pengguna")


@bp.route("/logout", methods=["POST"])
@login_required
def logout():
    session.clear()
    flash("Anda telah keluar.", "ok")
    return redirect(url_for("auth.login"))
