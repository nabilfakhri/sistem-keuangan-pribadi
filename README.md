# sistem-keuangan-pribadi

Aplikasi Pencatatan Keuangan Pribadi (Personal Finance Tracker) — proyek Praktikum Sistem Informasi.
Implementasi dari rancangan Modul 1–6 (Problem, Requirement, Business Process, Use Case, Database, UI/Prototype).

**Teknologi:** Python 3.12, Flask 3.1, SQLite 3 (skema diterjemahkan dari database MySQL Modul 5), HTML/CSS (mobile-first).

## Menjalankan
```
pip install -r requirements.txt
flask --app run init-db     # membuat database dari database/schema.sql + seed.sql
python run.py               # buka http://127.0.0.1:5000
```

## Akun contoh
| Peran | Email | Kata sandi |
|---|---|---|
| Pengguna | siti.aulia@mail.com | siti12345 |
| Orang Tua | wawan@mail.com | wawan12345 |
| Orang Tua | kokom@mail.com | kokom12345 |

Pada halaman login pilih peran "Pengguna" atau "Orang Tua".

## Struktur
```
app/            kode aplikasi (routes = controller, models = akses data, services = logika, templates = tampilan)
database/       schema.sql, seed.sql (SQLite) dan keuangan_pribadi.sql (asli Modul 5, MySQL)
tests/          bukti_modul7.py, bukti_modul8.py, test_modul9.py (35 test case)
```

## Pengujian
```
python tests/test_modul9.py uji .      # menjalankan 35 test case, hasil ke m9_uji.json
```
Test case TC-31 membutuhkan Playwright + Chromium (untuk memeriksa tampilan layar ponsel).
