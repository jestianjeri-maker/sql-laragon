# Sistem Bank Sampah

Aplikasi desktop Python Tkinter + SQLite untuk mencatat setoran sampah nasabah
(UAS Pemrograman Berorientasi Objek, tema 5).

## Menjalankan

```
python main.py
```

Butuh Python 3.8 atau lebih baru. Tidak ada library tambahan.
Di Linux, jika Tkinter belum ada: `sudo apt install python3-tk`.

## Login

Username `admin`, password `admin123`.

## Struktur

| File | Isi |
|---|---|
| `models.py` | ABC `Setoran`, subclass `SetoranOrganik` dan `SetoranAnorganik` |
| `exceptions.py` | Custom exception |
| `database.py` | Class `Database` (CRUD SQLite) |
| `main.py` | Class `AplikasiGUI` (Tkinter) |
| `login.py` | Class `HalamanLogin` |
| `animasi.py` | Class `AnimasiSampah` (Canvas) |
| `tema.py` | Warna dan gaya |
| `bank_sampah.db` | Database berisi data contoh |

## Aturan perhitungan (tarif contoh)

| Kategori | Jenis (Rp/kg) | Nilai | Poin |
|---|---|---|---|
| Organik | Sisa Makanan 1.000, Daun Kering 500, Kulit Buah 800 | berat x tarif | 1 per kg |
| Anorganik | Plastik 3.000, Kertas 2.000, Logam 5.000, Kaca 1.500 | berat x tarif, bonus 10% mulai 10 kg | 2 per kg |

Poin dibulatkan ke bawah.
