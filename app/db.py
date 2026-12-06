"""Koneksi database dan inisialisasi (Aktivitas 3 — Hubungkan Database)."""
import os
import sqlite3
from decimal import Decimal

import click
from flask import current_app, g
from werkzeug.security import generate_password_hash

sqlite3.register_adapter(Decimal, str)

# Kata sandi akun demo (hanya untuk data contoh; di database disimpan sebagai hash)
AKUN_DEMO = {
    "siti.aulia@mail.com": ("pengguna", "siti12345"),
    "wawan@mail.com": ("orang_tua", "wawan12345"),
    "kokom@mail.com": ("orang_tua", "kokom12345"),
}


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(e=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    """Membuat ulang database dari schema.sql, seed.sql, lalu mengisi hash kata sandi."""
    path = current_app.config["DATABASE"]
    os.makedirs(os.path.dirname(path), exist_ok=True)
    db = get_db()
    base = os.path.join(current_app.root_path, "..", "database")
    for nama in ("schema.sql", "seed.sql"):
        with open(os.path.join(base, nama), encoding="utf-8") as f:
            db.executescript(f.read())
    for email, (tabel, sandi) in AKUN_DEMO.items():
        db.execute(f"UPDATE {tabel} SET password = ? WHERE email = ?",
                   (generate_password_hash(sandi, method="pbkdf2:sha256"), email))
    db.commit()


@click.command("init-db")
def init_db_command():
    """Buat ulang database dan isi data contoh."""
    init_db()
    click.echo("Database diinisialisasi.")


def init_app(app):
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db_command)
