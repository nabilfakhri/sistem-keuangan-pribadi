"""Fungsi bantu: format rupiah dan pembacaan angka dari form."""
import re
from decimal import Decimal, InvalidOperation


JUMLAH_MAKS = Decimal("9999999999.99")   # kapasitas kolom DECIMAL(12,2)
PESAN_MAKS = "Jumlah melebihi batas maksimum Rp 9.999.999.999,99."


def rupiah(nilai):
    """12345678 -> 'Rp 12.345.678' (desimal hanya ditampilkan jika ada)."""
    if nilai is None:
        nilai = 0
    d = Decimal(str(nilai))
    negatif = d < 0
    d = abs(d)
    bulat = int(d)
    sen = int((d - bulat) * 100)
    teks = f"{bulat:,}".replace(",", ".")
    if sen:
        teks += f",{sen:02d}"
    return ("− " if negatif else "") + "Rp " + teks


def parse_jumlah(teks):
    """Mengubah teks dari form menjadi Decimal. Mengembalikan None jika bukan angka.
    Menerima format Indonesia: '28.000' (ribuan), '1.234,56' (ribuan + desimal), '12,5' (desimal), 'Rp 5000'."""
    if teks is None:
        return None
    t = teks.strip().replace("Rp", "").replace("rp", "").replace(" ", "")
    if not t:
        return None
    if "," in t and "." in t:
        t = t.replace(".", "").replace(",", ".")          # 1.234,56 -> 1234.56
    elif "." in t and re.fullmatch(r"\d{1,3}(\.\d{3})+", t):
        t = t.replace(".", "")                            # 28.000 -> 28000
    elif "," in t:
        t = t.replace(",", ".")                           # 12,5 -> 12.5
    try:
        d = Decimal(t)
    except InvalidOperation:
        return None
    return d if d.is_finite() else None                   # tolak NaN / Infinity
