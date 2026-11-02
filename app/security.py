"""Authentication, authorization (role), dan proteksi CSRF."""
import secrets
from functools import wraps

from flask import abort, flash, g, redirect, request, session, url_for


def csrf_token():
    if "_csrf" not in session:
        session["_csrf"] = secrets.token_hex(16)
    return session["_csrf"]


def periksa_csrf():
    if request.method == "POST":
        sent = request.form.get("_csrf", "")
        if not sent or sent != session.get("_csrf"):
            abort(400, "Token keamanan tidak valid. Muat ulang halaman lalu coba lagi.")


def muat_user():
    g.user = None
    if "user_id" in session:
        g.user = {"id": session["user_id"], "role": session["role"], "nama": session["nama"],
                  "id_pengguna": session["id_pengguna"]}


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if g.user is None:
            flash("Silakan masuk terlebih dahulu.", "warn")
            return redirect(url_for("auth.login"))
        return view(*args, **kwargs)
    return wrapped


def role_required(role):
    """Authorization: hanya role tertentu yang boleh mengakses halaman."""
    def deco(view):
        @wraps(view)
        @login_required
        def wrapped(*args, **kwargs):
            if g.user["role"] != role:
                abort(403)
            return view(*args, **kwargs)
        return wrapped
    return deco
