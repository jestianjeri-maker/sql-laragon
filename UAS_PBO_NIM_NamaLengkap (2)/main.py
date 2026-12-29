"""Antarmuka GUI Tkinter aplikasi Bank Sampah."""

import sqlite3
import tkinter as tk
from datetime import date
from tkinter import messagebox, ttk

from animasi import latar_animasi
from database import Database
from exceptions import BankSampahError, DataTidakDitemukanError
from login import HalamanLogin
from models import DAFTAR_KATEGORI, buat_setoran, format_angka
from tema import HIJAU_TUA, pasang_tema


class AplikasiGUI(tk.Tk):
    KOLOM = (
        ("id", "ID", 45), ("nama", "Nama Nasabah", 160),
        ("kategori", "Kategori", 90), ("jenis", "Jenis", 110),
        ("berat", "Berat (kg)", 80), ("tanggal", "Tanggal", 95),
        ("nilai", "Nilai (Rp)", 100), ("poin", "Poin", 60),
    )

    def __init__(self, database):
        super().__init__()
        self.db = database
        self.data = {}   # dictionary of objects: {id: Setoran}

        self.title("Sistem Bank Sampah")
        self.geometry("920x660")
        self.minsize(860, 600)
        pasang_tema(self)
        self.tampilkan_login()

    # ---------- Pergantian halaman ----------
    def _kosongkan(self):
        for anak in self.winfo_children():
            anak.destroy()

    def tampilkan_login(self):
        self._kosongkan()
        HalamanLogin(self, self.db, self.tampilkan_utama).pack(
            fill="both", expand=True)

    def tampilkan_utama(self, username):
        self._kosongkan()
        self.data = {}

        self.var_nama = tk.StringVar()
        self.var_kategori = tk.StringVar()
        self.var_jenis = tk.StringVar()
        self.var_berat = tk.StringVar()
        self.var_tanggal = tk.StringVar(value=date.today().isoformat())
        self.var_ringkasan = tk.StringVar()
        self.var_status = tk.StringVar(value=f"Selamat datang, {username}.")

        self.header = latar_animasi(
            self, judul="\u267b  Sistem Bank Sampah", jumlah=8,
            height=92, bg=HIJAU_TUA)
        self.header.pack(fill="x")
        self._buat_form()
        self._buat_tombol()
        self._buat_tabel()
        self._muat_data()

    # ---------- Tata letak ----------
    def _buat_form(self):
        frame = ttk.LabelFrame(self, text="Data Setoran", padding=10)
        frame.pack(fill="x", padx=10, pady=(10, 5))
        frame.columnconfigure(1, weight=1)
        frame.columnconfigure(3, weight=1)

        def label(teks, baris, kolom):
            ttk.Label(frame, text=teks).grid(
                row=baris, column=kolom, sticky="w", padx=5, pady=4)

        label("Nama Nasabah", 0, 0)
        ttk.Entry(frame, textvariable=self.var_nama).grid(
            row=0, column=1, sticky="ew", padx=5)

        label("Tanggal (YYYY-MM-DD)", 0, 2)
        ttk.Entry(frame, textvariable=self.var_tanggal).grid(
            row=0, column=3, sticky="ew", padx=5)

        label("Kategori", 1, 0)
        pilihan_kategori = ttk.Combobox(
            frame, textvariable=self.var_kategori, state="readonly",
            values=list(DAFTAR_KATEGORI))
        pilihan_kategori.grid(row=1, column=1, sticky="ew", padx=5)
        pilihan_kategori.bind("<<ComboboxSelected>>", self._ganti_kategori)

        label("Jenis Sampah", 1, 2)
        self.pilihan_jenis = ttk.Combobox(
            frame, textvariable=self.var_jenis, state="readonly")
        self.pilihan_jenis.grid(row=1, column=3, sticky="ew", padx=5)

        label("Berat (kg)", 2, 0)
        ttk.Entry(frame, textvariable=self.var_berat).grid(
            row=2, column=1, sticky="ew", padx=5)

    def _buat_tombol(self):
        frame = ttk.Frame(self)
        frame.pack(fill="x", padx=10, pady=5)
        for teks, perintah in (
                ("Tambah", self.tambah), ("Ubah", self.ubah),
                ("Hapus", self.hapus), ("Bersihkan", self.bersihkan)):
            ttk.Button(frame, text=teks, command=perintah).pack(
                side="left", padx=(0, 8))
        ttk.Button(frame, text="Keluar", command=self.tampilkan_login).pack(
            side="right")

    def _buat_tabel(self):
        ttk.Label(self, textvariable=self.var_status, relief="sunken",
                  anchor="w", padding=3).pack(side="bottom", fill="x")
        ttk.Label(self, textvariable=self.var_ringkasan, padding=(10, 5)).pack(
            side="bottom", anchor="w")

        frame = ttk.Frame(self)
        frame.pack(fill="both", expand=True, padx=10, pady=5)
        self.tabel = ttk.Treeview(
            frame, columns=[k[0] for k in self.KOLOM],
            show="headings", selectmode="browse")
        self.tabel.tag_configure("selang", background="#F1F8E9")
        for kunci, judul, lebar in self.KOLOM:
            self.tabel.heading(kunci, text=judul)
            self.tabel.column(kunci, width=lebar, anchor="w")
        gulir = ttk.Scrollbar(frame, orient="vertical", command=self.tabel.yview)
        self.tabel.configure(yscrollcommand=gulir.set)
        self.tabel.pack(side="left", fill="both", expand=True)
        gulir.pack(side="right", fill="y")
        self.tabel.bind("<<TreeviewSelect>>", self._pilih_baris)

    # ---------- Bantuan ----------
    def _ganti_kategori(self, _event=None):
        kelas = DAFTAR_KATEGORI[self.var_kategori.get()]
        self.pilihan_jenis["values"] = list(kelas.TARIF)
        self.var_jenis.set("")

    def _baca_form(self, id_setoran=None):
        return buat_setoran(
            self.var_kategori.get(), self.var_nama.get(), self.var_jenis.get(),
            self.var_berat.get(), self.var_tanggal.get(), id_setoran)

    def _id_terpilih(self):
        pilihan = self.tabel.selection()
        if not pilihan:
            raise DataTidakDitemukanError("Pilih dulu satu data pada tabel.")
        return int(pilihan[0])

    def _muat_data(self):
        try:
            data = self.db.ambil_semua()
        except (BankSampahError, sqlite3.Error) as error:
            messagebox.showerror("Gagal memuat data", str(error))
        else:
            self.data = data
            self.tabel.delete(*self.tabel.get_children())
            for id_, s in self.data.items():
                self.tabel.insert("", "end", iid=str(id_),
                                  tags=("selang",) if id_ % 2 else (), values=(
                    id_, s.nama, s.kategori, s.jenis, f"{s.berat:g}",
                    s.tanggal, format_angka(s.hitung_nilai()), s.hitung_poin()))
        finally:
            self._perbarui_ringkasan()

    def _perbarui_ringkasan(self):
        semua = self.data.values()
        self.var_ringkasan.set(
            f"Jumlah setoran: {len(self.data)}   |   "
            f"Total berat: {sum(s.berat for s in semua):g} kg   |   "
            f"Total nilai: Rp{format_angka(sum(s.hitung_nilai() for s in semua))}   |   "
            f"Total poin: {sum(s.hitung_poin() for s in semua)}")

    def _pilih_baris(self, _event=None):
        pilihan = self.tabel.selection()
        if not pilihan:
            return
        s = self.data[int(pilihan[0])]
        self.var_nama.set(s.nama)
        self.var_kategori.set(s.kategori)
        self._ganti_kategori()
        self.var_jenis.set(s.jenis)
        self.var_berat.set(f"{s.berat:g}")
        self.var_tanggal.set(s.tanggal)

    # ---------- CRUD ----------
    def tambah(self):
        try:
            setoran = self._baca_form()
            self.db.tambah(setoran)
        except BankSampahError as error:
            messagebox.showwarning("Input tidak valid", str(error))
            self.var_status.set(f"Gagal menambah: {error}")
        except sqlite3.Error as error:
            messagebox.showerror("Error database", str(error))
            self.var_status.set("Gagal menambah: error database.")
        else:
            self.bersihkan()
            self.var_status.set(f"Ditambahkan: {setoran}")
            self.header.rayakan(f"+{setoran.hitung_poin()} poin")
            self._muat_data()
        finally:
            self._perbarui_ringkasan()

    def ubah(self):
        try:
            setoran = self._baca_form(self._id_terpilih())
            self.db.ubah(setoran)
        except BankSampahError as error:
            messagebox.showwarning("Tidak bisa mengubah", str(error))
            self.var_status.set(f"Gagal mengubah: {error}")
        except sqlite3.Error as error:
            messagebox.showerror("Error database", str(error))
            self.var_status.set("Gagal mengubah: error database.")
        else:
            self.bersihkan()
            self.var_status.set(f"Diubah: {setoran}")
            self._muat_data()
        finally:
            self._perbarui_ringkasan()

    def hapus(self):
        try:
            id_setoran = self._id_terpilih()
            if not messagebox.askyesno("Konfirmasi", f"Hapus data ID {id_setoran}?"):
                return
            self.db.hapus(id_setoran)
        except BankSampahError as error:
            messagebox.showwarning("Tidak bisa menghapus", str(error))
            self.var_status.set(f"Gagal menghapus: {error}")
        except sqlite3.Error as error:
            messagebox.showerror("Error database", str(error))
            self.var_status.set("Gagal menghapus: error database.")
        else:
            self.bersihkan()
            self.var_status.set(f"Data ID {id_setoran} dihapus.")
            self._muat_data()
        finally:
            self._perbarui_ringkasan()

    def bersihkan(self):
        for variabel in (self.var_nama, self.var_kategori,
                         self.var_jenis, self.var_berat):
            variabel.set("")
        self.var_tanggal.set(date.today().isoformat())
        self.pilihan_jenis["values"] = []
        self.tabel.selection_remove(*self.tabel.selection())


if __name__ == "__main__":
    try:
        database = Database()
    except sqlite3.Error as error:
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("Database tidak bisa dibuka", str(error))
        root.destroy()
    else:
        AplikasiGUI(database).mainloop()