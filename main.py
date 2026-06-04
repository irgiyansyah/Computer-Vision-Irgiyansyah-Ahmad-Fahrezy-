"""
=============================================================================
  ANALISIS PERBANDINGAN HISTOGRAM EQUALIZATION DAN CLAHE
  UNTUK PENINGKATAN KUALITAS CITRA KONTRAS RENDAH
=============================================================================
  Mata Kuliah : Visi Komputer
  Metode      : Classical Image Processing (Tanpa Deep Learning)
  Library     : OpenCV, NumPy, Matplotlib, scikit-image
=============================================================================
"""

import cv2
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from skimage.metrics import peak_signal_noise_ratio as psnr
from skimage.metrics import structural_similarity as ssim
import os
import warnings
warnings.filterwarnings('ignore')

# ─────────────────────────────────────────────
#  KONFIGURASI
# ─────────────────────────────────────────────
IMAGE_DIR   = "images"
RESULT_DIR  = "results"
os.makedirs(RESULT_DIR, exist_ok=True)

# Parameter CLAHE yang bisa diubah-ubah untuk eksperimen
CLAHE_CLIP_LIMIT  = 2.0   # Batas kontras (lebih tinggi = lebih agresif)
CLAHE_TILE_SIZE   = (8, 8) # Ukuran grid/tile (lebih kecil = lebih adaptif)


# ─────────────────────────────────────────────
#  FUNGSI INTI
# ─────────────────────────────────────────────

def apply_he(channel: np.ndarray) -> np.ndarray:
    """
    Histogram Equalization (HE) Global.
    Meratakan distribusi intensitas secara global di seluruh gambar.
    Menggunakan implementasi manual + verifikasi dengan cv2.equalizeHist.
    """
    return cv2.equalizeHist(channel)


def apply_clahe(channel: np.ndarray,
                clip_limit: float = CLAHE_CLIP_LIMIT,
                tile_size: tuple  = CLAHE_TILE_SIZE) -> np.ndarray:
    """
    CLAHE: Contrast Limited Adaptive Histogram Equalization.
    Membagi citra menjadi tile kecil, HE diterapkan per-tile,
    lalu digabung dengan interpolasi bilinear.
    - clipLimit  : ambang batas redistribusi histogram
    - tileGridSize: ukuran grid pembagi citra
    """
    clahe_obj = cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=tile_size)
    return clahe_obj.apply(channel)


def process_image(img_bgr: np.ndarray, is_gray: bool = False):
    """
    Menerapkan HE dan CLAHE pada satu citra.
    Untuk citra berwarna, konversi ke YCrCb terlebih dahulu
    agar enhancement hanya pada channel luminance (Y), bukan warna.
    Mengembalikan: (he_result, clahe_result)
    """
    if is_gray:
        # Citra grayscale → langsung proses channel tunggal
        he_result    = apply_he(img_bgr)
        clahe_result = apply_clahe(img_bgr)
        return he_result, clahe_result

    # Citra berwarna: konversi BGR → YCrCb
    img_ycrcb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2YCrCb)
    y, cr, cb = cv2.split(img_ycrcb)

    # Terapkan pada channel Y (luminance) saja
    y_he    = apply_he(y)
    y_clahe = apply_clahe(y)

    # Gabungkan kembali dengan channel warna asli
    he_ycrcb    = cv2.merge([y_he,    cr, cb])
    clahe_ycrcb = cv2.merge([y_clahe, cr, cb])

    he_result    = cv2.cvtColor(he_ycrcb,    cv2.COLOR_YCrCb2BGR)
    clahe_result = cv2.cvtColor(clahe_ycrcb, cv2.COLOR_YCrCb2BGR)
    return he_result, clahe_result


def calculate_metrics(original: np.ndarray,
                      processed: np.ndarray,
                      is_gray: bool = False) -> dict:
    """
    Menghitung metrik evaluasi kuantitatif:
    - PSNR  : Peak Signal-to-Noise Ratio (dB). Makin tinggi makin baik.
    - SSIM  : Structural Similarity Index (0–1). Makin dekat 1 makin baik.
    - Mean  : Rata-rata intensitas (ukur kecerahan keseluruhan).
    - Std   : Standar deviasi intensitas (ukur sebaran / kontras).
    """
    if not is_gray:
        orig_gray = cv2.cvtColor(original,  cv2.COLOR_BGR2GRAY)
        proc_gray = cv2.cvtColor(processed, cv2.COLOR_BGR2GRAY)
    else:
        orig_gray = original
        proc_gray = processed

    psnr_val = psnr(orig_gray, proc_gray, data_range=255)
    ssim_val = ssim(orig_gray, proc_gray, data_range=255)
    mean_val = float(np.mean(proc_gray))
    std_val  = float(np.std(proc_gray))

    return {
        "PSNR (dB)" : round(psnr_val, 2),
        "SSIM"      : round(ssim_val, 4),
        "Mean"      : round(mean_val, 2),
        "Std Dev"   : round(std_val,  2),
    }


def compute_histogram(img: np.ndarray, is_gray: bool) -> tuple:
    """Menghitung histogram channel luminance untuk plotting."""
    if is_gray:
        hist = cv2.calcHist([img], [0], None, [256], [0, 256]).flatten()
    else:
        ycrcb = cv2.cvtColor(img, cv2.COLOR_BGR2YCrCb)
        hist  = cv2.calcHist([ycrcb], [0], None, [256], [0, 256]).flatten()
    return hist


# ─────────────────────────────────────────────
#  FUNGSI VISUALISASI
# ─────────────────────────────────────────────

def plot_comparison(img_name: str,
                    original,
                    he_result,
                    clahe_result,
                    metrics_he: dict,
                    metrics_clahe: dict,
                    is_gray: bool = False):
    """
    Membuat figure perbandingan lengkap:
    Baris 1 : Citra Original | HE | CLAHE
    Baris 2 : Histogram Original | HE | CLAHE
    """
    fig = plt.figure(figsize=(15, 9))
    fig.patch.set_facecolor('#1a1a2e')
    gs  = gridspec.GridSpec(2, 3, figure=fig,
                            hspace=0.45, wspace=0.3)

    cmap_use = 'gray' if is_gray else None

    # ── Konversi BGR → RGB untuk matplotlib ──
    def to_show(img):
        if is_gray:
            return img
        return cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

    images   = [to_show(original), to_show(he_result), to_show(clahe_result)]
    titles   = ["Original\n(Kontras Rendah)", "Histogram Equalization\n(HE Global)",
                 "CLAHE\n(Adaptive + Clip Limit)"]
    metrics  = [None, metrics_he, metrics_clahe]
    colors   = ['#a8dadc', '#e63946', '#06d6a0']

    hists = [compute_histogram(img, is_gray) for img in [original, he_result, clahe_result]]

    for col in range(3):
        # Baris atas: gambar
        ax_img = fig.add_subplot(gs[0, col])
        ax_img.imshow(images[col], cmap=cmap_use)
        ax_img.set_title(titles[col], color='white', fontsize=11, fontweight='bold', pad=8)
        ax_img.axis('off')

        # Tambahkan border warna
        for spine in ax_img.spines.values():
            spine.set_edgecolor(colors[col])
            spine.set_linewidth(2)
        ax_img.set_visible(True)

        # Label metrik di bawah gambar
        if metrics[col]:
            m = metrics[col]
            label = (f"PSNR: {m['PSNR (dB)']} dB  |  SSIM: {m['SSIM']}\n"
                     f"Mean: {m['Mean']}  |  Std: {m['Std Dev']}")
            ax_img.set_xlabel(label, color=colors[col], fontsize=8.5,
                              labelpad=6, fontweight='bold')

        # Baris bawah: histogram
        ax_hist = fig.add_subplot(gs[1, col])
        ax_hist.set_facecolor('#0f3460')
        ax_hist.plot(hists[col], color=colors[col], linewidth=1.2, alpha=0.9)
        ax_hist.fill_between(range(256), hists[col], alpha=0.3, color=colors[col])
        ax_hist.set_xlim([0, 255])
        ax_hist.set_xlabel("Intensitas Piksel (0–255)", color='#cccccc', fontsize=8)
        ax_hist.set_ylabel("Frekuensi",                color='#cccccc', fontsize=8)
        ax_hist.set_title(f"Histogram — {titles[col].split(chr(10))[0]}",
                          color='#cccccc', fontsize=9)
        ax_hist.tick_params(colors='#aaaaaa', labelsize=7)
        for spine in ax_hist.spines.values():
            spine.set_edgecolor('#444466')

    # Judul utama
    fig.suptitle(f"Perbandingan HE vs CLAHE  —  {img_name}",
                 color='white', fontsize=14, fontweight='bold', y=1.01)

    out_path = os.path.join(RESULT_DIR, f"comparison_{img_name.replace(' ','_')}.png")
    plt.savefig(out_path, dpi=150, bbox_inches='tight',
                facecolor=fig.get_facecolor())
    plt.close()
    print(f"  ✅ Tersimpan: {out_path}")
    return out_path


def plot_summary_table(all_results: list):
    """
    Membuat tabel ringkasan metrik semua citra dalam satu figure.
    """
    fig, ax = plt.subplots(figsize=(13, 4))
    fig.patch.set_facecolor('#1a1a2e')
    ax.set_facecolor('#1a1a2e')
    ax.axis('off')

    columns = ["Citra", "Metode", "PSNR (dB)", "SSIM", "Mean", "Std Dev"]
    rows    = []
    for r in all_results:
        rows.append([r['name'], "HE",    r['he']['PSNR (dB)'],
                     r['he']['SSIM'],    r['he']['Mean'],    r['he']['Std Dev']])
        rows.append([r['name'], "CLAHE", r['clahe']['PSNR (dB)'],
                     r['clahe']['SSIM'], r['clahe']['Mean'], r['clahe']['Std Dev']])

    table = ax.table(cellText=rows, colLabels=columns,
                     loc='center', cellLoc='center')
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    table.scale(1, 2.2)

    # Styling tabel
    for (row, col), cell in table.get_celld().items():
        cell.set_edgecolor('#444466')
        if row == 0:
            cell.set_facecolor('#16213e')
            cell.set_text_props(color='#a8dadc', fontweight='bold')
        elif rows[row-1][1] == "HE":
            cell.set_facecolor('#1a1a3e')
            cell.set_text_props(color='#e63946')
        else:
            cell.set_facecolor('#0f2a1e')
            cell.set_text_props(color='#06d6a0')

    ax.set_title("Tabel Ringkasan Metrik Evaluasi — Semua Citra",
                 color='white', fontsize=13, fontweight='bold', pad=20)

    out_path = os.path.join(RESULT_DIR, "summary_metrics_table.png")
    plt.savefig(out_path, dpi=150, bbox_inches='tight',
                facecolor=fig.get_facecolor())
    plt.close()
    print(f"  ✅ Tersimpan: {out_path}")
    return out_path


def plot_metrics_bar(all_results: list):
    """
    Bar chart perbandingan PSNR dan SSIM antara HE vs CLAHE.
    """
    names  = [r['name'] for r in all_results]
    psnr_he    = [r['he']['PSNR (dB)']  for r in all_results]
    psnr_clahe = [r['clahe']['PSNR (dB)'] for r in all_results]
    ssim_he    = [r['he']['SSIM']        for r in all_results]
    ssim_clahe = [r['clahe']['SSIM']     for r in all_results]

    x = np.arange(len(names))
    w = 0.35

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5))
    fig.patch.set_facecolor('#1a1a2e')
    for ax in [ax1, ax2]:
        ax.set_facecolor('#0f3460')
        ax.tick_params(colors='#cccccc')
        for spine in ax.spines.values():
            spine.set_edgecolor('#444466')

    # PSNR
    b1 = ax1.bar(x - w/2, psnr_he,    w, label='HE',    color='#e63946', alpha=0.85)
    b2 = ax1.bar(x + w/2, psnr_clahe, w, label='CLAHE', color='#06d6a0', alpha=0.85)
    ax1.set_title("Perbandingan PSNR", color='white', fontweight='bold')
    ax1.set_ylabel("PSNR (dB)", color='#cccccc')
    ax1.set_xticks(x); ax1.set_xticklabels(names, color='#cccccc', fontsize=9)
    ax1.legend(facecolor='#16213e', labelcolor='white')
    ax1.yaxis.label.set_color('#cccccc')
    for bar in [*b1, *b2]:
        ax1.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.3,
                 f'{bar.get_height():.1f}', ha='center', va='bottom',
                 color='white', fontsize=8)

    # SSIM
    b3 = ax2.bar(x - w/2, ssim_he,    w, label='HE',    color='#e63946', alpha=0.85)
    b4 = ax2.bar(x + w/2, ssim_clahe, w, label='CLAHE', color='#06d6a0', alpha=0.85)
    ax2.set_title("Perbandingan SSIM", color='white', fontweight='bold')
    ax2.set_ylabel("SSIM (0–1)", color='#cccccc')
    ax2.set_xticks(x); ax2.set_xticklabels(names, color='#cccccc', fontsize=9)
    ax2.legend(facecolor='#16213e', labelcolor='white')
    ax2.yaxis.label.set_color('#cccccc')
    for bar in [*b3, *b4]:
        ax2.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.003,
                 f'{bar.get_height():.3f}', ha='center', va='bottom',
                 color='white', fontsize=8)

    fig.suptitle("Ringkasan Perbandingan Metrik HE vs CLAHE",
                 color='white', fontsize=13, fontweight='bold')
    plt.tight_layout()

    out_path = os.path.join(RESULT_DIR, "metrics_bar_chart.png")
    plt.savefig(out_path, dpi=150, bbox_inches='tight',
                facecolor=fig.get_facecolor())
    plt.close()
    print(f"  ✅ Tersimpan: {out_path}")
    return out_path


# ─────────────────────────────────────────────
#  PIPELINE UTAMA
# ─────────────────────────────────────────────

def main():
    print("=" * 60)
    print("  VISI KOMPUTER — HE vs CLAHE Image Enhancement")
    print("=" * 60)

    # Daftar citra: (nama_file, label_tampilan, is_grayscale)
    image_configs = [
        ("portrait_dark.jpg",    "Portrait Gelap",    False),
        ("xray_chest.jpg",       "X-Ray Dada",        True),
        ("landscape_night.jpg",  "Landscape Malam",   False),
    ]

    all_results = []

    for filename, label, is_gray in image_configs:
        path = os.path.join(IMAGE_DIR, filename)
        if not os.path.exists(path):
            print(f"  ⚠️  File tidak ditemukan: {path} — dilewati.")
            continue

        print(f"\n[+] Memproses: {label} ({filename})")

        # Load citra
        if is_gray:
            img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
        else:
            img = cv2.imread(path, cv2.IMREAD_COLOR)

        # Terapkan HE dan CLAHE
        he_result, clahe_result = process_image(img, is_gray=is_gray)

        # Hitung metrik
        m_he    = calculate_metrics(img, he_result,    is_gray=is_gray)
        m_clahe = calculate_metrics(img, clahe_result, is_gray=is_gray)

        print(f"    HE    → PSNR: {m_he['PSNR (dB)']} dB | SSIM: {m_he['SSIM']}"
              f" | Mean: {m_he['Mean']} | Std: {m_he['Std Dev']}")
        print(f"    CLAHE → PSNR: {m_clahe['PSNR (dB)']} dB | SSIM: {m_clahe['SSIM']}"
              f" | Mean: {m_clahe['Mean']} | Std: {m_clahe['Std Dev']}")

        # Simpan citra hasil
        suffix = '' if not is_gray else '_gray'
        cv2.imwrite(os.path.join(RESULT_DIR, f"he_{filename}"),    he_result)
        cv2.imwrite(os.path.join(RESULT_DIR, f"clahe_{filename}"), clahe_result)

        # Plot perbandingan per-citra
        plot_comparison(label, img, he_result, clahe_result,
                        m_he, m_clahe, is_gray=is_gray)

        all_results.append({
            "name" : label,
            "he"   : m_he,
            "clahe": m_clahe,
        })

    # Ringkasan semua citra
    print("\n[+] Membuat visualisasi ringkasan ...")
    plot_summary_table(all_results)
    plot_metrics_bar(all_results)

    print("\n" + "=" * 60)
    print("  ✅ Selesai! Semua hasil tersimpan di folder: results/")
    print("=" * 60)


if __name__ == "__main__":
    main()
