"""Fungsi bantu: format rupiah dan pembacaan angka dari form."""
from decimal import Decimal, InvalidOperation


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
    """Mengubah teks dari form menjadi Decimal. Mengembalikan None jika bukan angka."""
    try:
        return Decimal(teks.strip())
    except (InvalidOperation, AttributeError):
        return None
