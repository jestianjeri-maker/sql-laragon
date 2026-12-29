"""Halaman login."""

import sqlite3
import tkinter as tk
from tkinter import ttk

from animasi import latar_animasi
from exceptions import BankSampahError
from tema import HIJAU_TUA, HURUF, MERAH, PUTIH


class HalamanLogin(tk.Frame):
    def __init__(self, induk, database, saat_berhasil):
        super().__init__(induk)
        self.db = database
        self.saat_berhasil = saat_berhasil
        self.id_jadwal = None
        self.var_username = tk.StringVar()
        self.var_password = tk.StringVar()
        self.var_pesan = tk.StringVar()

        latar_animasi(self, jumlah=18).pack(fill="both", expand=True)
        self.kartu = tk.Frame(self, bg=PUTIH, padx=40, pady=28)
        self._isi_kartu()
        self._geser_masuk(1.4)

    def _isi_kartu(self):
        def label(teks, **opsi):
            opsi.setdefault("fg", HIJAU_TUA)
            tk.Label(self.kartu, text=teks, bg=PUTIH, **opsi).pack(anchor="w")

        label("\u267b  Bank Sampah", font=(HURUF, 22, "bold"))
        label("Silakan masuk untuk melanjutkan")
        label("Username")
        isian_user = ttk.Entry(self.kartu, textvariable=self.var_username,
                               width=30)
        isian_user.pack(fill="x", pady=(0, 8))
        label("Password")
        isian_pass = ttk.Entry(self.kartu, textvariable=self.var_password,
                               show="*")
        isian_pass.pack(fill="x")
        tk.Label(self.kartu, textvariable=self.var_pesan, bg=PUTIH,
                 fg=MERAH, wraplength=240).pack(pady=6)
        ttk.Button(self.kartu, text="Masuk", command=self.masuk).pack(fill="x")
        for isian in (isian_user, isian_pass):
            isian.bind("<Return>", lambda _e: self.masuk())
        isian_user.focus_set()

    # ---------- Animasi kartu ----------
    def _geser_masuk(self, rely):
        """Kartu meluncur dari bawah ke tengah."""
        rely = max(0.47, rely - max(0.01, (rely - 0.47) * 0.18))
        self.kartu.place(relx=0.5, rely=rely, anchor="center")
        if rely > 0.47:
            self.id_jadwal = self.after(20, self._geser_masuk, rely)

    def _goyang(self, langkah=(-14, 14, -10, 10, -5, 5, 0)):
        """Kartu bergetar jika login gagal."""
        self.kartu.place(relx=0.5, rely=0.47, anchor="center", x=langkah[0])
        if len(langkah) > 1:
            self.id_jadwal = self.after(40, self._goyang, langkah[1:])

    def _hentikan(self):
        if self.id_jadwal:
            self.after_cancel(self.id_jadwal)
            self.id_jadwal = None

    def masuk(self):
        username = self.var_username.get().strip()
        try:
            self.db.cek_login(username, self.var_password.get())
        except (BankSampahError, sqlite3.Error) as error:
            self.var_pesan.set(str(error))
            self.var_password.set("")
            self._hentikan()
            self._goyang()
        else:
            self._hentikan()
            self.saat_berhasil(username)
        finally:
            self.var_password.set("")