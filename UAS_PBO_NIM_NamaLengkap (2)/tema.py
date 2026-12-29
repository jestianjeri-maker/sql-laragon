"""Warna dan gaya tampilan aplikasi."""

from tkinter import ttk

HIJAU_TUA = "#1B5E20"
HIJAU = "#2E7D32"
HIJAU_MUDA = "#E8F5E9"
PUTIH = "#FFFFFF"
MERAH = "#C62828"
HURUF = "Segoe UI"


def pasang_tema(jendela):
    jendela.configure(bg=HIJAU_MUDA)
    gaya = ttk.Style(jendela)
    gaya.theme_use("clam")
    gaya.configure(".", background=HIJAU_MUDA, font=(HURUF, 10))
    gaya.configure("TLabelframe.Label", foreground=HIJAU_TUA,
                   font=(HURUF, 11, "bold"))
    gaya.configure("TButton", background=HIJAU, foreground=PUTIH,
                   padding=(16, 7), borderwidth=0, font=(HURUF, 10, "bold"))
    gaya.map("TButton", background=[("active", HIJAU_TUA)])
    gaya.configure("Treeview", rowheight=28, background=PUTIH,
                   fieldbackground=PUTIH)
    gaya.map("Treeview", background=[("selected", HIJAU)],
             foreground=[("selected", PUTIH)])
    gaya.configure("Treeview.Heading", background=HIJAU_TUA,
                   foreground=PUTIH, font=(HURUF, 10, "bold"))
    gaya.map("Treeview.Heading", background=[("active", HIJAU)])
