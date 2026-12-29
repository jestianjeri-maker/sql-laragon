"""Koneksi SQLite dan query CRUD."""

import hashlib
import hmac
import os
import sqlite3
from contextlib import closing
from pathlib import Path

from exceptions import (DataTidakDitemukanError, InputKosongError,
                        LoginGagalError)
from models import buat_setoran

LOKASI_DB = Path(__file__).with_name("bank_sampah.db")


class Database:
    def __init__(self, lokasi=LOKASI_DB):
        self.__lokasi = lokasi
        self.__buat_tabel()
        self.__buat_admin()

    def __jalankan(self, sql, parameter=()):
        """Menjalankan satu query tulis, commit, lalu menutup koneksi."""
        with closing(sqlite3.connect(self.__lokasi)) as koneksi:
            with koneksi:   # commit otomatis, rollback jika error
                kursor = koneksi.execute(sql, parameter)
                return kursor.lastrowid, kursor.rowcount

    def __buat_tabel(self):
        self.__jalankan(
            """CREATE TABLE IF NOT EXISTS setoran (
                   id       INTEGER PRIMARY KEY AUTOINCREMENT,
                   nama     TEXT NOT NULL,
                   kategori TEXT NOT NULL,
                   jenis    TEXT NOT NULL,
                   berat    REAL NOT NULL CHECK (berat > 0),
                   tanggal  TEXT NOT NULL
               )""")

    # ---------- LOGIN ----------
    @staticmethod
    def __acak_password(password, salt):
        return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 100_000)

    def __buat_admin(self):
        """Akun awal admin / admin123. Password disimpan dalam bentuk hash."""
        self.__jalankan(
            "CREATE TABLE IF NOT EXISTS pengguna ("
            "username TEXT PRIMARY KEY, salt BLOB NOT NULL, hash BLOB NOT NULL)")
        salt = os.urandom(16)
        self.__jalankan(
            "INSERT OR IGNORE INTO pengguna VALUES (?, ?, ?)",
            ("admin", salt, self.__acak_password("admin123", salt)))

    def cek_login(self, username, password):
        if not username:
            raise InputKosongError("Username")
        if not password:
            raise InputKosongError("Password")
        with closing(sqlite3.connect(self.__lokasi)) as koneksi:
            baris = koneksi.execute(
                "SELECT salt, hash FROM pengguna WHERE username=?",
                (username,)).fetchone()
        if baris is None or not hmac.compare_digest(
                baris[1], self.__acak_password(password, baris[0])):
            raise LoginGagalError("Username atau password salah.")

    # ---------- CREATE ----------
    def tambah(self, setoran):
        id_baru, _ = self.__jalankan(
            "INSERT INTO setoran (nama, kategori, jenis, berat, tanggal) "
            "VALUES (?, ?, ?, ?, ?)",
            (setoran.nama, setoran.kategori, setoran.jenis,
             setoran.berat, setoran.tanggal))
        return id_baru

    # ---------- READ ----------
    def ambil_semua(self):
        """Mengembalikan dictionary of objects: {id: Setoran}."""
        with closing(sqlite3.connect(self.__lokasi)) as koneksi:
            baris = koneksi.execute(
                "SELECT id, nama, kategori, jenis, berat, tanggal "
                "FROM setoran ORDER BY id").fetchall()
        return {
            id_: buat_setoran(kategori, nama, jenis, berat, tanggal, id_)
            for id_, nama, kategori, jenis, berat, tanggal in baris
        }

    # ---------- UPDATE ----------
    def ubah(self, setoran):
        _, jumlah = self.__jalankan(
            "UPDATE setoran SET nama=?, kategori=?, jenis=?, berat=?, "
            "tanggal=? WHERE id=?",
            (setoran.nama, setoran.kategori, setoran.jenis,
             setoran.berat, setoran.tanggal, setoran.id_setoran))
        if jumlah == 0:
            raise DataTidakDitemukanError("Data yang akan diubah tidak ditemukan.")

    # ---------- DELETE ----------
    def hapus(self, id_setoran):
        _, jumlah = self.__jalankan(
            "DELETE FROM setoran WHERE id=?", (id_setoran,))
        if jumlah == 0:
            raise DataTidakDitemukanError("Data yang akan dihapus tidak ditemukan.")