"""Custom exception untuk aturan bisnis aplikasi Bank Sampah."""


class BankSampahError(Exception):
    """Induk semua error aturan bisnis."""


class InputKosongError(BankSampahError):
    def __init__(self, nama_field):
        super().__init__(f"{nama_field} tidak boleh kosong.")


class BeratTidakValidError(BankSampahError):
    """Berat bukan angka, nol, negatif, atau melebihi batas."""


class FormatTanggalError(BankSampahError):
    """Tanggal tidak sesuai format YYYY-MM-DD."""


class KategoriTidakValidError(BankSampahError):
    """Kategori atau jenis sampah tidak terdaftar."""


class LoginGagalError(BankSampahError):
    """Username atau password salah."""


class DataTidakDitemukanError(BankSampahError):
    """ID setoran tidak ada di database atau belum dipilih."""