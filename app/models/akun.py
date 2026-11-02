from werkzeug.security import check_password_hash

TABEL = {"pengguna": ("pengguna", "id_pengguna"), "orang_tua": ("orang_tua", "id_orang_tua")}


def cari_by_email(db, peran, email):
    tabel, _ = TABEL[peran]
    return db.execute(f"SELECT * FROM {tabel} WHERE email = ?", (email,)).fetchone()


def verifikasi(db, peran, email, sandi):
    """Mengembalikan baris akun jika email dan kata sandi cocok, selain itu None."""
    akun = cari_by_email(db, peran, email)
    if akun is not None and check_password_hash(akun["password"], sandi):
        return akun
    return None
