import sqlite3

from flask import Flask, redirect, render_template, url_for

from . import db
from .config import Config
from .utils import parse_jumlah, rupiah
from .security import csrf_token, muat_user, periksa_csrf


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)

    db.init_app(app)
    app.before_request(muat_user)
    app.before_request(periksa_csrf)
    app.jinja_env.globals["csrf_token"] = csrf_token
    app.jinja_env.filters["rupiah"] = rupiah
    app.jinja_env.filters["rupiah_teks"] = lambda t: rupiah(parse_jumlah(t))

    from .routes import anggaran, auth, dashboard, kategori, laporan, orangtua, riwayat, transaksi
    for modul in (anggaran, auth, dashboard, kategori, laporan, orangtua, riwayat, transaksi):
        app.register_blueprint(modul.bp)

    @app.route("/")
    def index():
        return redirect(url_for("auth.login"))

    def _error(kode, pesan):
        return render_template("error.html", kode=kode, pesan=pesan), kode

    @app.errorhandler(sqlite3.Error)
    def edb(e):
        app.logger.error("Kesalahan database: %s", e)
        return _error(503, "Terjadi masalah pada database. Silakan coba lagi beberapa saat.")

    @app.errorhandler(400)
    def e400(e):
        return _error(400, e.description)

    @app.errorhandler(403)
    def e403(e):
        return _error(403, "Anda tidak memiliki hak akses ke halaman ini.")

    @app.errorhandler(404)
    def e404(e):
        return _error(404, "Halaman tidak ditemukan.")

    return app
