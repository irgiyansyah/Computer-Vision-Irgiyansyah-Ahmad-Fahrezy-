# 🖼️ HE vs CLAHE — Image Contrast Enhancement
**Tugas Project Visi Komputer | Semester Akhir 2025/2026**

---

## 📋 Deskripsi
Project ini membandingkan dua metode peningkatan kontras citra secara kuantitatif dan kualitatif:
- **Histogram Equalization (HE)** — metode global klasik
- **CLAHE** — Contrast Limited Adaptive Histogram Equalization

---

## 📁 Struktur Folder
```
project_visi_komputer/
├── main.py             ← Script utama (jalankan ini)
├── README.md           ← Instruksi ini
├── requirements.txt    ← Daftar library
├── images/             ← Citra input (kontras rendah)
│   ├── portrait_dark.jpg
│   ├── xray_chest.jpg
│   └── landscape_night.jpg
└── results/            ← Output otomatis setelah dijalankan
    ├── comparison_*.png       (visualisasi perbandingan per citra)
    ├── summary_metrics_table.png
    ├── metrics_bar_chart.png
    ├── he_*.jpg               (hasil HE)
    └── clahe_*.jpg            (hasil CLAHE)
```

---

## ⚙️ Cara Menjalankan

### 1. Install dependensi
```bash
pip install -r requirements.txt
```

### 2. Jalankan program
```bash
python main.py
```

### 3. Lihat hasil
Semua output tersimpan otomatis di folder `results/`

---

## 📦 Requirements
- Python 3.8+
- opencv-python >= 4.5
- numpy >= 1.21
- matplotlib >= 3.4
- scikit-image >= 0.18

---

## 🔧 Kustomisasi Parameter
Buka `main.py` dan ubah bagian **KONFIGURASI**:
```python
CLAHE_CLIP_LIMIT = 2.0    # Naikkan untuk kontras lebih kuat (maks ~4.0)
CLAHE_TILE_SIZE  = (8, 8) # Perkecil untuk adaptasi lebih lokal (min 4x4)
```

---

## 📊 Metrik yang Digunakan
| Metrik | Keterangan | Nilai Ideal |
|--------|-----------|-------------|
| PSNR   | Peak Signal-to-Noise Ratio | Makin tinggi makin baik |
| SSIM   | Structural Similarity Index | Mendekati 1.0 |
| Mean   | Rata-rata kecerahan piksel | Sesuai kebutuhan |
| Std Dev| Ukuran sebaran kontras | Makin besar = kontras lebih tinggi |

---

## 📝 Catatan Teknis
- Untuk **citra berwarna**: enhancement hanya pada channel **Y (luminance)** dalam ruang warna YCrCb, agar warna asli tidak terdistorsi.
- Untuk **citra grayscale** (X-ray): langsung diproses pada channel tunggal.
- Tidak menggunakan library deep learning (sesuai ketentuan tugas).
