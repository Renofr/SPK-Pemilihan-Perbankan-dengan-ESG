# Sistem Pendukung Keputusan (SPK) - Pemilihan Perbankan dengan ESG

Aplikasi Decision Support System (DSS) untuk evaluasi perbankan berdasarkan kriteria Environmental, Social, dan Governance (ESG) menggunakan metode **SAW (Simple Additive Weighting)** dan **TOPSIS (Technique for Order Preference by Similarity to Ideal Solution)**.

## 📋 Daftar Isi
- [Fitur](#fitur)
- [Persyaratan Sistem](#persyaratan-sistem)
- [Instalasi](#instalasi)
- [Cara Penggunaan](#cara-penggunaan)
- [Kriteria Evaluasi](#kriteria-evaluasi)
- [Metode](#metode)
- [Struktur Folder](#struktur-folder)

---

## ✨ Fitur

✅ **Input Data Manual** - User bisa mengedit data bank dan kriteria
✅ **Metode SAW** - Simple Additive Weighting untuk ranking alternatif
✅ **Metode TOPSIS** - Menggunakan ideal solution dan negative ideal solution
✅ **Data Dummy** - 5 bank dengan 6 kriteria ESG sudah ter-load
✅ **Export Excel** - Simpan hasil ranking ke file .xlsx
✅ **GUI PyQt6** - Interface yang user-friendly

---

## 🖥️ Persyaratan Sistem

- **Python** 3.8 atau lebih tinggi
- **Windows/Mac/Linux**
- RAM minimal 2GB
- Koneksi internet (untuk install dependencies)

---

## 📦 Instalasi

### 1️⃣ Clone Repository
```bash
git clone https://github.com/Renofr/SPK-Pemilihan-Perbankan-dengan-ESG.git
cd SPK-Pemilihan-Perbankan-dengan-ESG
```

### 2️⃣ Buat Virtual Environment (Opsional tapi Recommended)
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Mac/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3️⃣ Install Dependencies
```bash
pip install -r requirements.txt
```

**Atau install secara manual:**
```bash
pip install PyQt6
pip install numpy
pip install openpyxl
```

### 4️⃣ Verifikasi Instalasi
```bash
python -c "import PyQt6; import numpy; print('✓ Dependencies OK')"
```

---

## 🚀 Cara Penggunaan

### Menjalankan Aplikasi
```bash
python main.py
```

Aplikasi akan membuka GUI dengan 3 tab utama.

### Langkah-Langkah:

#### **Tab 1: Criteria & Weights** 📊
- Lihat 6 kriteria ESG dengan bobot
- Edit nama kriteria, tipe (Benefit/Cost), atau bobot jika perlu
- Klik **"Apply Criteria & Go to Data Input"** untuk lanjut

#### **Tab 2: Input Data** 📝
- Lihat data 5 bank (BCA, BNI, Mandiri, BTN, BRI)
- Edit nilai data sesuai kebutuhan
- Setiap kriteria bisa diubah dengan double spin box

#### **Tab 3: Results** 📈
**Tombol Calculate:**
- **Calculate SAW** → Hitung dengan metode SAW
- **Calculate TOPSIS** → Hitung dengan metode TOPSIS
- **Export Results** → Simpan ke Excel

**Hasil menampilkan:**
- Rank (Urutan)
- Alternative (Nama Bank)
- Score (Nilai Skor)
- Method (SAW/TOPSIS)

---

## 📊 Kriteria Evaluasi

| Kode | Kriteria | Jenis | Bobot |
|------|----------|-------|-------|
| C1 | Emisi GRK | Cost | 0.15 |
| C2 | Konsumsi Energi | Cost | 0.15 |
| C3 | Pegawai Perempuan (%) | Benefit | 0.175 |
| C4 | Penyelesaian Keluhan (%) | Benefit | 0.175 |
| C5 | Pemasok Lokal (%) | Benefit | 0.175 |
| C6 | TJSL | Benefit | 0.175 |
| **Total** | | | **1.0** |

**Keterangan:**
- **Cost** = Semakin kecil nilai, semakin baik (misal: emisi rendah)
- **Benefit** = Semakin besar nilai, semakin baik (misal: pegawai perempuan tinggi)

---

## 🔬 Metode

### SAW (Simple Additive Weighting)

**Rumus:**
$$V_i = \sum_{j=1}^{n} w_j \times r_{ij}$$

**Langkah:**
1. Normalisasi Decision Matrix (min-max)
2. Kalikan setiap nilai normalisasi dengan bobot
3. Jumlahkan hasil untuk setiap alternatif
4. Ranking berdasarkan skor tertinggi

---

### TOPSIS (Technique for Order Preference by Similarity to Ideal Solution)

**Rumus:**
$$C_i = \frac{D^-_i}{D^+_i + D^-_i}$$

**Langkah:**
1. Normalisasi menggunakan vector normalization
2. Hitung Ideal Solution (max untuk benefit, min untuk cost)
3. Hitung Negative Ideal Solution
4. Hitung jarak ke ideal dan negative ideal
5. Hitung closeness coefficient
6. Ranking berdasarkan closeness tertinggi

**Keuntungan TOPSIS:**
- Mempertimbangkan solusi ideal dan non-ideal
- Lebih objektif dalam penilaian
- Cocok untuk masalah multi-kriteria kompleks

---

## 📁 Struktur Folder

```
SPK-Pemilihan-Perbankan-dengan-ESG/
│
├── main.py                          # File utama aplikasi
├── main_simple.py                   # Versi simplifikasi (opsional)
├── requirements.txt                 # List dependencies
├── README.md                         # Dokumentasi ini
│
├── methods/                         # Folder metode MCDA
│   ├── __init__.py
│   ├── saw.py                       # Implementasi SAW
│   ├── topsis.py                    # Implementasi TOPSIS
│   ├── vikor.py                     # Implementasi VIKOR
│   ├── ahp.py                       # Implementasi AHP
│   └── ...
│
├── utils/                           # Folder utility
│   ├── __init__.py
│   ├── normalization.py             # Normalisasi matriks
│   ├── weighting.py                 # Perhitungan bobot
│   └── validation.py                # Validasi data
│
├── config.py                        # Konfigurasi aplikasi
└── data/                            # Folder data (opsional)
    └── sample_data.xlsx             # Contoh data (jika ada)
```

---

## 🔧 Troubleshooting

### Error: "No module named 'PyQt6'"
```bash
pip install PyQt6
```

### Error: "No module named 'numpy'"
```bash
pip install numpy
```

### Error: "No module named 'openpyxl'"
```bash
pip install openpyxl
```

### Aplikasi Crash saat Calculate
- Pastikan data sudah di-input dengan benar
- Cek tidak ada nilai kosong atau format salah
- Buka terminal dengan admin privileges

---

## 📌 Data Dummy

Aplikasi sudah dilengkapi data dummy 5 bank untuk testing:

**Bank yang tersedia:**
1. **BCA** - Bank Central Asia
2. **BNI** - Bank Negara Indonesia
3. **Mandiri** - Bank Mandiri
4. **BTN** - Bank Tabungan Negara
5. **BRI** - Bank Rakyat Indonesia

Anda bisa mengedit atau menambah bank sesuai kebutuhan.

---

## 💾 Export Hasil

Klik **"Export Results"** untuk menyimpan hasil ranking ke file Excel (.xlsx) dengan format:

| Rank | Alternative | Score | Method |
|------|-------------|-------|--------|
| 1 | BCA | 0.742568 | SAW |
| 2 | BNI | 0.631245 | SAW |
| ... | ... | ... | ... |

---

## 📞 Kontribusi

Jika ada bug atau ingin menambah fitur:
1. Fork repository ini
2. Buat branch baru (`git checkout -b feature/nama-fitur`)
3. Commit perubahan (`git commit -m 'Add nama-fitur'`)
4. Push ke branch (`git push origin feature/nama-fitur`)
5. Buat Pull Request

---

## 📄 Lisensi

Project ini menggunakan lisensi **MIT**. Bebas digunakan untuk keperluan pendidikan dan komersial.

---

## 👤 Penulis

**Ren Ofr**  
- GitHub: [@Renofr](https://github.com/Renofr)

---

## 📚 Referensi

1. **SAW Method**: Fishburn, P.C. (1967). Additive Utility Functions with Finite Set of Consequences
2. **TOPSIS Method**: Hwang, C.L. & Yoon, K. (1981). Multiple Attribute Decision Making
3. **ESG Criteria**: MSCI ESG Research, Refinitiv ESG Scores

---

## 🎯 Quick Start

```bash
# 1. Clone repo
git clone https://github.com/Renofr/SPK-Pemilihan-Perbankan-dengan-ESG.git
cd SPK-Pemilihan-Perbankan-dengan-ESG

# 2. Setup virtual environment
python -m venv venv
venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run aplikasi
python main.py
```

**Aplikasi siap digunakan!** 🚀

---

**Last Updated**: January 7, 2026  
**Version**: 1.0.0
