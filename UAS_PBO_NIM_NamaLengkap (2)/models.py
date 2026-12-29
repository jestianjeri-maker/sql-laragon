"""Class entitas: Setoran (abstract), SetoranOrganik, SetoranAnorganik."""

import math
from abc import ABC, abstractmethod
from datetime import datetime

from exceptions import (BeratTidakValidError, FormatTanggalError,
                        InputKosongError, KategoriTidakValidError)


def format_angka(angka):
    """Format ribuan gaya Indonesia: 39600 -> 39.600."""
    return f"{angka:,}".replace(",", ".")


class Setoran(ABC):
    """Abstract Base Class untuk satu setoran sampah nasabah."""

    KATEGORI = ""
    TARIF = {}              # jenis sampah -> rupiah per kg
    BERAT_MAKSIMAL = 1000   # kg per setoran

    def __init__(self, nama, jenis, berat, tanggal, id_setoran=None):
        self.__id = id_setoran
        # Penugasan di bawah melewati setter, sehingga langsung divalidasi.
        self.nama = nama
        self.jenis = jenis
        self.berat = berat
        self.tanggal = tanggal

    # ---------- Encapsulation: getter dan setter ----------
    @property
    def id_setoran(self):
        return self.__id

    @property
    def nama(self):
        return self.__nama

    @nama.setter
    def nama(self, nilai):
        nilai = str(nilai).strip()
        if not nilai:
            raise InputKosongError("Nama nasabah")
        self.__nama = nilai

    @property
    def jenis(self):
        return self.__jenis

    @jenis.setter
    def jenis(self, nilai):
        if not nilai:
            raise InputKosongError("Jenis sampah")
        if nilai not in self.TARIF:
            raise KategoriTidakValidError(
                f"Jenis '{nilai}' bukan sampah {self.KATEGORI}.")
        self.__jenis = nilai

    @property
    def berat(self):
        return self.__berat

    @berat.setter
    def berat(self, nilai):
        teks = str(nilai).strip().replace(",", ".")
        if not teks:
            raise InputKosongError("Berat")
        try:
            angka = float(teks)
        except ValueError:
            raise BeratTidakValidError("Berat harus berupa angka.") from None
        if not math.isfinite(angka) or angka <= 0:
            raise BeratTidakValidError("Berat harus lebih besar dari 0 kg.")
        if angka > self.BERAT_MAKSIMAL:
            raise BeratTidakValidError(
                f"Berat maksimal {self.BERAT_MAKSIMAL} kg per setoran.")
        self.__berat = angka

    @property
    def tanggal(self):
        return self.__tanggal

    @tanggal.setter
    def tanggal(self, nilai):
        nilai = str(nilai).strip()
        if not nilai:
            raise InputKosongError("Tanggal")
        try:
            hasil = datetime.strptime(nilai, "%Y-%m-%d")
        except ValueError:
            raise FormatTanggalError(
                "Tanggal harus berformat YYYY-MM-DD, contoh 2026-12-29.") from None
        self.__tanggal = hasil.strftime("%Y-%m-%d")

    @property
    def kategori(self):
        return self.KATEGORI

    # ---------- Abstraction: wajib diisi subclass ----------
    @abstractmethod
    def hitung_nilai(self):
        """Nilai rupiah setoran."""

    @abstractmethod
    def hitung_poin(self):
        """Poin yang diperoleh nasabah."""

    # ---------- Dunder method ----------
    def __str__(self):
        return (f"{self.nama} - {self.jenis} ({self.kategori}), "
                f"{self.berat:g} kg, Rp{format_angka(self.hitung_nilai())}")

    def __repr__(self):
        return (f"{type(self).__name__}(id={self.id_setoran}, "
                f"nama={self.nama!r}, jenis={self.jenis!r}, "
                f"berat={self.berat}, tanggal={self.tanggal!r})")


class SetoranOrganik(Setoran):
    """Sampah organik: nilai = berat x tarif, 1 poin per kg."""

    KATEGORI = "Organik"
    TARIF = {"Sisa Makanan": 1000, "Daun Kering": 500, "Kulit Buah": 800}

    def __init__(self, nama, jenis, berat, tanggal, id_setoran=None):
        super().__init__(nama, jenis, berat, tanggal, id_setoran)

    def hitung_nilai(self):
        return round(self.berat * self.TARIF[self.jenis])

    def hitung_poin(self):
        return int(self.berat)


class SetoranAnorganik(Setoran):
    """Sampah anorganik: bonus 10% mulai 10 kg, 2 poin per kg."""

    KATEGORI = "Anorganik"
    TARIF = {"Plastik": 3000, "Kertas": 2000, "Logam": 5000, "Kaca": 1500}
    BATAS_BONUS = 10   # kg
    PERSEN_BONUS = 10

    def __init__(self, nama, jenis, berat, tanggal, id_setoran=None):
        super().__init__(nama, jenis, berat, tanggal, id_setoran)

    def hitung_nilai(self):
        nilai = self.berat * self.TARIF[self.jenis]
        if self.berat >= self.BATAS_BONUS:
            nilai += nilai * self.PERSEN_BONUS / 100
        return round(nilai)

    def hitung_poin(self):
        return int(self.berat * 2)


DAFTAR_KATEGORI = {
    SetoranOrganik.KATEGORI: SetoranOrganik,
    SetoranAnorganik.KATEGORI: SetoranAnorganik,
}


def buat_setoran(kategori, nama, jenis, berat, tanggal, id_setoran=None):
    """Membuat object subclass yang sesuai dengan kategori."""
    if not kategori:
        raise InputKosongError("Kategori")
    if kategori not in DAFTAR_KATEGORI:
        raise KategoriTidakValidError(f"Kategori '{kategori}' tidak dikenal.")
    kelas = DAFTAR_KATEGORI[kategori]
    return kelas(nama, jenis, berat, tanggal, id_setoran)