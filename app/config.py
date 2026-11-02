"""Konfigurasi aplikasi. Dipisahkan dari logika bisnis (Configuration != Business Logic)."""
import os

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "ganti-nilai-ini-di-produksi")
    DATABASE = os.environ.get("KEUANGAN_DB", os.path.join(BASE_DIR, "instance", "keuangan.db"))
    TESTING = False
