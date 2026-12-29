"""Animasi: daun, botol, dan kertas jatuh ke tong daur ulang."""

import random
import tkinter as tk

from tema import HIJAU, HIJAU_TUA, HURUF, PUTIH


class AnimasiSampah(tk.Canvas):
    JEDA = 40   # milidetik antar frame

    def __init__(self, induk, judul="", jumlah=6, **opsi):
        super().__init__(induk, highlightthickness=0, **opsi)
        self.benda = []     # list of dictionary: benda yang sedang jatuh
        self.pesan = []     # teks poin yang melayang
        self.id_jadwal = None
        self.create_text(20, 30, text=judul, anchor="w", fill=PUTIH,
                         font=(HURUF, 20, "bold"), tags="judul")
        self.gambar_tong()
        for nomor in range(jumlah):
            self.benda.append(self.buat_benda(f"benda{nomor}"))
        self.gerak()

    def ukuran(self):
        lebar, tinggi = self.winfo_width(), self.winfo_height()
        if lebar <= 1:      # jendela belum digambar
            # winfo_pixels mengubah satuan seperti "7c" menjadi piksel
            lebar, tinggi = 920, self.winfo_pixels(self["height"])
        return lebar, tinggi

    def gambar_tong(self):
        self.create_polygon(8, 20, 62, 20, 56, 82, 14, 82, fill="#66BB6A",
                            outline=PUTIH, width=2, tags="tong")
        self.create_rectangle(3, 11, 67, 20, fill="#A5D6A7", outline=PUTIH,
                              tags="tong")
        self.create_text(35, 51, text="\u267b", fill=PUTIH,
                         font=(HURUF, 22), tags="tong")
        self.posisi_tong = (35, 46)

    def buat_benda(self, tag):
        jenis = random.choice(("daun", "botol", "kertas"))
        x = random.randint(20, 900)
        y = random.randint(-300, -20)
        if jenis == "daun":
            self.create_oval(x - 10, y - 6, x + 10, y + 6, fill="#AED581",
                             outline="", tags=tag)
            self.create_line(x - 13, y, x + 8, y, fill=HIJAU_TUA, tags=tag)
        elif jenis == "botol":
            self.create_rectangle(x - 3, y - 16, x + 3, y - 8,
                                  fill="#0277BD", outline="", tags=tag)
            self.create_rectangle(x - 7, y - 8, x + 7, y + 14,
                                  fill="#81D4FA", outline="", tags=tag)
        else:
            self.create_rectangle(x - 8, y - 10, x + 8, y + 10, fill=PUTIH,
                                  outline="#BDBDBD", tags=tag)
            for geser in (-4, 0, 4):
                self.create_line(x - 5, y + geser, x + 5, y + geser,
                                 fill="#9E9E9E", tags=tag)
        return {"tag": tag, "x": x, "y": y, "laju": random.uniform(1, 2.5),
                "goyang": random.choice((-1, 1))}

    def gerak(self):
        lebar, tinggi = self.ukuran()
        # Tong menempel di kanan bawah canvas.
        tong_x, tong_y = lebar - 55, tinggi - 40
        lama_x, lama_y = self.posisi_tong
        self.move("tong", tong_x - lama_x, tong_y - lama_y)
        self.posisi_tong = (tong_x, tong_y)

        for nomor, b in enumerate(self.benda):
            if random.random() < 0.04:
                b["goyang"] = -b["goyang"]
            dx = b["goyang"] * 0.8
            self.move(b["tag"], dx, b["laju"])
            b["x"] += dx
            b["y"] += b["laju"]
            if b["y"] > tinggi + 20:
                self.delete(b["tag"])
                self.benda[nomor] = self.buat_benda(b["tag"])

        for p in list(self.pesan):
            self.move(p["id"], 0, -1)
            p["umur"] -= 1
            if p["umur"] <= 0:
                self.delete(p["id"])
                self.pesan.remove(p)

        self.tag_raise("judul")
        self.tag_raise("tong")
        self.tag_raise("pesan")
        self.id_jadwal = self.after(self.JEDA, self.gerak)

    def rayakan(self, teks):
        """Teks melayang di dekat tong, dipakai setelah setoran berhasil."""
        x, y = self.posisi_tong
        nomor = self.create_text(x - 60, y + 10, text=teks, anchor="e",
                                 fill="#FFEB3B", font=(HURUF, 16, "bold"),
                                 tags="pesan")
        self.pesan.append({"id": nomor, "umur": 45})

    def destroy(self):
        if self.id_jadwal:
            self.after_cancel(self.id_jadwal)
            self.id_jadwal = None
        super().destroy()


def latar_animasi(induk, **opsi):
    opsi.setdefault("bg", HIJAU)
    return AnimasiSampah(induk, **opsi)