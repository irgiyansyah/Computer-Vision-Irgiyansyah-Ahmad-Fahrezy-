"""
Generator Laporan PDF — Tugas Project Visi Komputer
Template sesuai instruksi dosen: maks 10 halaman (tidak termasuk lampiran)
"""

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, Image, PageBreak, KeepTogether
)
from reportlab.platypus import ListFlowable, ListItem
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
import os

# ─── PATH ───────────────────────────────────
RESULT_DIR = "results"
OUTPUT_PDF = "results/Laporan_Project_Visi_Komputer.pdf"

# ─── WARNA ──────────────────────────────────
BIRU_TUA   = colors.HexColor("#16213e")
BIRU_MUDA  = colors.HexColor("#0f3460")
AKSEN_BIRU = colors.HexColor("#a8dadc")
AKSEN_MERAH= colors.HexColor("#e63946")
AKSEN_HIJAU= colors.HexColor("#06d6a0")
ABU_GELAP  = colors.HexColor("#444466")
ABU_TERANG = colors.HexColor("#cccccc")
PUTIH      = colors.white
HITAM      = colors.black
KUNING     = colors.HexColor("#ffd166")

PAGE_W, PAGE_H = A4


# ══════════════════════════════════════════════
#  HEADER & FOOTER PER HALAMAN
# ══════════════════════════════════════════════
class ReportCanvas(canvas.Canvas):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_header_footer(num_pages)
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)

    def draw_header_footer(self, page_count):
        self.saveState()
        page_num = self._pageNumber

        # ── Header bar ──
        self.setFillColor(BIRU_TUA)
        self.rect(0, PAGE_H - 1.5*cm, PAGE_W, 1.5*cm, fill=1, stroke=0)

        self.setFillColor(AKSEN_BIRU)
        self.setFont("Helvetica-Bold", 8)
        self.drawString(1.5*cm, PAGE_H - 0.9*cm,
                        "Laporan Project Visi Komputer — HE vs CLAHE")
        self.setFillColor(ABU_TERANG)
        self.setFont("Helvetica", 7)
        self.drawRightString(PAGE_W - 1.5*cm, PAGE_H - 0.9*cm,
                             "Semester Akhir 2025/2026")

        # ── Footer bar ──
        self.setFillColor(BIRU_TUA)
        self.rect(0, 0, PAGE_W, 1.0*cm, fill=1, stroke=0)

        self.setFillColor(ABU_TERANG)
        self.setFont("Helvetica", 7)
        self.drawString(1.5*cm, 0.35*cm,
                        "Mata Kuliah Visi Komputer | Teknik Informatika")
        self.drawRightString(PAGE_W - 1.5*cm, 0.35*cm,
                             f"Halaman {page_num} dari {page_count}")

        self.restoreState()


# ══════════════════════════════════════════════
#  STYLE
# ══════════════════════════════════════════════
def build_styles():
    base = getSampleStyleSheet()

    styles = {
        "judul_utama": ParagraphStyle(
            "judul_utama", parent=base["Title"],
            fontSize=18, textColor=PUTIH,
            backColor=BIRU_TUA, alignment=TA_CENTER,
            spaceAfter=6, spaceBefore=0,
            leftIndent=-1*cm, rightIndent=-1*cm,
            leading=24,
        ),
        "subjudul": ParagraphStyle(
            "subjudul", parent=base["Normal"],
            fontSize=10, textColor=AKSEN_BIRU,
            alignment=TA_CENTER, spaceAfter=4,
        ),
        "identitas": ParagraphStyle(
            "identitas", parent=base["Normal"],
            fontSize=10, textColor=HITAM,
            alignment=TA_CENTER, spaceAfter=3,
        ),
        "bab": ParagraphStyle(
            "bab", parent=base["Heading1"],
            fontSize=12, textColor=PUTIH,
            backColor=BIRU_MUDA,
            spaceBefore=14, spaceAfter=8,
            leftIndent=-0.5*cm, rightIndent=-0.5*cm,
            leading=18,
        ),
        "subbab": ParagraphStyle(
            "subbab", parent=base["Heading2"],
            fontSize=10, textColor=BIRU_MUDA,
            spaceBefore=8, spaceAfter=4,
            borderPad=2,
        ),
        "body": ParagraphStyle(
            "body", parent=base["Normal"],
            fontSize=10, textColor=HITAM,
            alignment=TA_JUSTIFY,
            spaceAfter=6, leading=15,
        ),
        "body_bold": ParagraphStyle(
            "body_bold", parent=base["Normal"],
            fontSize=10, textColor=HITAM,
            fontName="Helvetica-Bold",
            spaceAfter=4, leading=15,
        ),
        "caption": ParagraphStyle(
            "caption", parent=base["Normal"],
            fontSize=8, textColor=ABU_GELAP,
            alignment=TA_CENTER, spaceAfter=8,
            fontName="Helvetica-Oblique",
        ),
        "rumus": ParagraphStyle(
            "rumus", parent=base["Normal"],
            fontSize=10, textColor=BIRU_MUDA,
            alignment=TA_CENTER, spaceAfter=6,
            fontName="Courier-Bold",
        ),
        "pustaka": ParagraphStyle(
            "pustaka", parent=base["Normal"],
            fontSize=9, textColor=HITAM,
            alignment=TA_JUSTIFY,
            spaceAfter=5, leading=13,
            leftIndent=1*cm, firstLineIndent=-1*cm,
        ),
    }
    return styles


# ══════════════════════════════════════════════
#  KONTEN
# ══════════════════════════════════════════════
def build_story(styles):
    story = []
    S = styles

    # ── HALAMAN JUDUL ────────────────────────────────────────────────
    story.append(Spacer(1, 1.5*cm))
    story.append(Paragraph(
        "Analisis Perbandingan Histogram Equalization<br/>dan CLAHE untuk Peningkatan Kualitas<br/>Citra Kontras Rendah",
        S["judul_utama"]))
    story.append(Spacer(1, 0.4*cm))
    story.append(HRFlowable(width="100%", thickness=2,
                             color=AKSEN_BIRU, spaceAfter=10))
    story.append(Paragraph(
        "Tugas Project Individu — Mata Kuliah Visi Komputer", S["subjudul"]))
    story.append(Paragraph("Semester Akhir 2025/2026", S["subjudul"]))

    story.append(Spacer(1, 0.8*cm))

    # Kotak identitas
    id_data = [
        ["Nama",     ": [Nama Mahasiswa]"],
        ["NIM",      ": [NIM Mahasiswa]"],
        ["Kelas",    ": [Kelas/Program Studi]"],
        ["Dosen",    ": [Nama Dosen Pengampu]"],
        ["Deadline", ": 26 Mei 2025"],
    ]
    id_table = Table(id_data, colWidths=[4*cm, 10*cm])
    id_table.setStyle(TableStyle([
        ("BACKGROUND",  (0,0), (-1,-1), colors.HexColor("#f0f4ff")),
        ("TEXTCOLOR",   (0,0), (0,-1),  BIRU_MUDA),
        ("TEXTCOLOR",   (1,0), (1,-1),  HITAM),
        ("FONTNAME",    (0,0), (0,-1),  "Helvetica-Bold"),
        ("FONTNAME",    (1,0), (1,-1),  "Helvetica"),
        ("FONTSIZE",    (0,0), (-1,-1), 10),
        ("ROWBACKGROUNDS", (0,0), (-1,-1),
         [colors.HexColor("#eaf0ff"), colors.HexColor("#f5f8ff")]),
        ("BOX",         (0,0), (-1,-1), 1, BIRU_MUDA),
        ("GRID",        (0,0), (-1,-1), 0.5, ABU_TERANG),
        ("TOPPADDING",  (0,0), (-1,-1), 6),
        ("BOTTOMPADDING",(0,0),(-1,-1), 6),
        ("LEFTPADDING", (0,0), (-1,-1), 10),
    ]))
    story.append(id_table)
    story.append(PageBreak())


    # ── 1. PENDAHULUAN ────────────────────────────────────────────────
    story.append(Paragraph("1. Pendahuluan", S["bab"]))

    story.append(Paragraph("1.1 Latar Belakang", S["subbab"]))
    story.append(Paragraph(
        "Kualitas citra digital sangat dipengaruhi oleh kondisi pencahayaan saat "
        "pengambilan gambar. Citra yang diambil dalam kondisi cahaya rendah atau "
        "dengan sensor berkualitas rendah seringkali menghasilkan citra dengan "
        "kontras yang rendah, sehingga detail-detail penting sulit untuk dibedakan "
        "secara visual maupun komputasional.", S["body"]))
    story.append(Paragraph(
        "Permasalahan kontras rendah ini banyak ditemukan dalam berbagai bidang "
        "aplikasi, seperti citra medis (radiografi/X-ray), sistem pengawasan "
        "malam hari (CCTV), penginderaan jauh (remote sensing), serta fotografi "
        "umum pada kondisi minim cahaya. Peningkatan kualitas citra (image enhancement) "
        "menjadi tahap pra-pemrosesan yang sangat penting sebelum citra dianalisis "
        "lebih lanjut.", S["body"]))
    story.append(Paragraph(
        "Salah satu pendekatan paling umum dan efektif dalam peningkatan kontras "
        "adalah teknik berbasis histogram. Histogram Equalization (HE) merupakan "
        "metode klasik yang bekerja secara global pada seluruh citra, sementara "
        "CLAHE (Contrast Limited Adaptive Histogram Equalization) merupakan "
        "pengembangan yang lebih canggih dengan pendekatan adaptif per-region "
        "dan mekanisme pembatasan kontras.", S["body"]))

    story.append(Paragraph("1.2 Tujuan Proyek", S["subbab"]))
    goals = [
        "Mengimplementasikan metode Histogram Equalization (HE) dan CLAHE menggunakan Python dan OpenCV.",
        "Membandingkan performa kedua metode secara kuantitatif menggunakan metrik PSNR dan SSIM.",
        "Menganalisis kelebihan dan keterbatasan masing-masing metode pada berbagai jenis citra kontras rendah.",
        "Menyimpulkan metode yang lebih optimal untuk aplikasi peningkatan citra.",
    ]
    story.append(ListFlowable(
        [ListItem(Paragraph(g, S["body"]), leftIndent=15, bulletIndent=5)
         for g in goals],
        bulletType='bullet', bulletColor=AKSEN_MERAH,
    ))
    story.append(Spacer(1, 0.3*cm))


    # ── 2. TEORI PENDUKUNG ────────────────────────────────────────────
    story.append(Paragraph("2. Teori Pendukung", S["bab"]))

    story.append(Paragraph("2.1 Histogram Citra Digital", S["subbab"]))
    story.append(Paragraph(
        "Histogram citra digital adalah representasi grafis dari distribusi intensitas "
        "piksel dalam suatu citra. Untuk citra 8-bit, histogram memiliki 256 bin "
        "(rentang 0–255) di mana setiap bin merepresentasikan jumlah piksel yang "
        "memiliki intensitas tersebut. Citra dengan kontras rendah umumnya memiliki "
        "histogram yang terkonsentrasi pada rentang intensitas sempit.", S["body"]))

    story.append(Paragraph("2.2 Histogram Equalization (HE)", S["subbab"]))
    story.append(Paragraph(
        "Histogram Equalization adalah teknik pemrosesan citra yang bertujuan untuk "
        "meningkatkan kontras global dengan cara meratakan distribusi histogram. "
        "Secara matematis, transformasi dilakukan menggunakan Cumulative Distribution "
        "Function (CDF) dari histogram citra:", S["body"]))

    story.append(Paragraph("s = T(r) = (L-1) * CDF(r)", S["rumus"]))
    story.append(Paragraph(
        "di mana <i>s</i> adalah intensitas output, <i>r</i> adalah intensitas input, "
        "<i>L</i> adalah jumlah level intensitas (256), dan CDF adalah fungsi distribusi "
        "kumulatif yang dinormalisasi. Kelemahan utama HE adalah sifatnya yang global "
        "sehingga dapat menyebabkan over-enhancement pada area yang sudah terang dan "
        "amplifikasi noise yang tidak diinginkan.", S["body"]))

    story.append(Paragraph("2.3 CLAHE (Contrast Limited Adaptive Histogram Equalization)",
                            S["subbab"]))
    story.append(Paragraph(
        "CLAHE merupakan pengembangan dari metode AHE (Adaptive Histogram Equalization) "
        "yang dikembangkan oleh Karel Zuiderveld (1994). Berbeda dengan HE yang bekerja "
        "secara global, CLAHE membagi citra menjadi blok-blok kecil (tile) yang "
        "kemudian dilakukan histogram equalization secara lokal pada tiap tile.", S["body"]))

    story.append(Paragraph(
        "Inovasi kunci CLAHE adalah mekanisme <b>clip limit</b> — yaitu pembatasan "
        "tinggi histogram sebelum dilakukan pemerataan. Piksel yang melampaui batas "
        "ini didistribusikan secara merata ke seluruh histogram, sehingga amplifikasi "
        "noise dapat dikendalikan. Tahap akhir adalah interpolasi bilinear antar-tile "
        "untuk menghindari artefak batas blok.", S["body"]))

    # Tabel perbandingan singkat
    story.append(Paragraph("2.4 Perbandingan Konseptual HE vs CLAHE", S["subbab"]))
    cmp_data = [
        ["Aspek",            "Histogram Equalization (HE)", "CLAHE"],
        ["Pendekatan",       "Global (seluruh citra)",      "Lokal (per tile/grid)"],
        ["Pengendalian noise","Tidak ada",                  "Clip Limit"],
        ["Parameter",        "Tidak ada",                   "clipLimit, tileGridSize"],
        ["Kompleksitas",     "O(N)",                        "O(N x tiles)"],
        ["Kecepatan",        "Sangat cepat",                "Lebih lambat (relatif)"],
        ["Risiko artefak",   "Over-enhancement global",     "Rendah (interpolasi)"],
    ]
    cmp_table = Table(cmp_data, colWidths=[4.5*cm, 6*cm, 6*cm])
    cmp_table.setStyle(TableStyle([
        ("BACKGROUND",  (0,0), (-1,0),  BIRU_TUA),
        ("TEXTCOLOR",   (0,0), (-1,0),  PUTIH),
        ("FONTNAME",    (0,0), (-1,0),  "Helvetica-Bold"),
        ("ROWBACKGROUNDS", (0,1), (-1,-1),
         [colors.HexColor("#f0f4ff"), colors.HexColor("#ffffff")]),
        ("TEXTCOLOR",   (0,1), (0,-1),  BIRU_MUDA),
        ("FONTNAME",    (0,1), (0,-1),  "Helvetica-Bold"),
        ("FONTSIZE",    (0,0), (-1,-1), 9),
        ("GRID",        (0,0), (-1,-1), 0.5, ABU_TERANG),
        ("BOX",         (0,0), (-1,-1), 1,   BIRU_MUDA),
        ("TOPPADDING",  (0,0), (-1,-1), 5),
        ("BOTTOMPADDING",(0,0),(-1,-1), 5),
        ("LEFTPADDING", (0,0), (-1,-1), 7),
        ("ALIGN",       (0,0), (-1,-1), "LEFT"),
    ]))
    story.append(cmp_table)
    story.append(Paragraph("Tabel 1. Perbandingan konseptual HE vs CLAHE", S["caption"]))
    story.append(PageBreak())


    # ── 3. METODOLOGI ─────────────────────────────────────────────────
    story.append(Paragraph("3. Metodologi", S["bab"]))

    story.append(Paragraph("3.1 Dataset Citra", S["subbab"]))
    story.append(Paragraph(
        "Eksperimen dilakukan pada tiga kategori citra kontras rendah yang mewakili "
        "aplikasi nyata yang berbeda:", S["body"]))

    ds_data = [
        ["No", "Nama Citra",         "Tipe",       "Resolusi", "Keterangan"],
        ["1",  "Portrait Gelap",     "BGR (3ch)",  "300×300",  "Simulasi foto wajah under-exposure"],
        ["2",  "X-Ray Dada",         "Grayscale",  "300×300",  "Simulasi citra radiografi kontras rendah"],
        ["3",  "Landscape Malam",    "BGR (3ch)",  "300×400",  "Simulasi foto outdoor kondisi malam"],
    ]
    ds_table = Table(ds_data, colWidths=[0.8*cm, 3.5*cm, 2.5*cm, 2.2*cm, 7.5*cm])
    ds_table.setStyle(TableStyle([
        ("BACKGROUND",  (0,0), (-1,0),  BIRU_TUA),
        ("TEXTCOLOR",   (0,0), (-1,0),  PUTIH),
        ("FONTNAME",    (0,0), (-1,0),  "Helvetica-Bold"),
        ("FONTSIZE",    (0,0), (-1,-1), 8.5),
        ("ROWBACKGROUNDS", (0,1), (-1,-1),
         [colors.HexColor("#f0f4ff"), colors.HexColor("#ffffff")]),
        ("GRID",        (0,0), (-1,-1), 0.5, ABU_TERANG),
        ("BOX",         (0,0), (-1,-1), 1,   BIRU_MUDA),
        ("ALIGN",       (0,0), (0,-1),  "CENTER"),
        ("TOPPADDING",  (0,0), (-1,-1), 5),
        ("BOTTOMPADDING",(0,0),(-1,-1), 5),
        ("LEFTPADDING", (0,0), (-1,-1), 6),
    ]))
    story.append(ds_table)
    story.append(Paragraph("Tabel 2. Dataset citra yang digunakan dalam eksperimen",
                            S["caption"]))

    story.append(Paragraph("3.2 Tahapan Pemrosesan", S["subbab"]))
    steps = [
        "<b>Pemuatan Citra:</b> Citra dimuat menggunakan cv2.imread() dengan mode grayscale untuk X-ray dan BGR untuk citra berwarna.",
        "<b>Konversi Ruang Warna:</b> Untuk citra berwarna, konversi BGR → YCrCb dilakukan agar enhancement hanya diterapkan pada channel Y (luminance), sehingga warna asli tidak terdistorsi.",
        "<b>Penerapan HE:</b> cv2.equalizeHist() diterapkan pada channel Y (atau grayscale langsung), yang bekerja secara global pada seluruh histogram.",
        "<b>Penerapan CLAHE:</b> cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8)) diinisialisasi, kemudian .apply() diterapkan pada channel yang sama.",
        "<b>Rekonstruksi Warna:</b> Channel Y yang telah dienhance digabungkan kembali dengan channel Cr dan Cb asli, lalu dikonversi kembali ke BGR.",
        "<b>Evaluasi Metrik:</b> PSNR dan SSIM dihitung antara citra original vs hasil, bersama dengan statistik mean dan standar deviasi intensitas.",
        "<b>Visualisasi:</b> Hasil disimpan dalam bentuk comparison plot (citra + histogram berdampingan) dan grafik ringkasan.",
    ]
    story.append(ListFlowable(
        [ListItem(Paragraph(s, S["body"]), leftIndent=15, bulletIndent=5,
                  value=i+1)
         for i, s in enumerate(steps)],
        bulletType='1',
    ))

    story.append(Paragraph("3.3 Parameter Implementasi", S["subbab"]))
    param_data = [
        ["Parameter",          "Nilai",     "Keterangan"],
        ["CLAHE Clip Limit",   "2.0",       "Batas redistribusi histogram (default optimal)"],
        ["CLAHE Tile Size",    "8 × 8",     "Grid pembagi citra (lebih kecil = lebih adaptif)"],
        ["Ruang Warna Proses", "YCrCb (Y)", "Hanya channel luminance yang diproses"],
        ["Bit Depth",          "8-bit",     "Rentang intensitas 0–255"],
        ["Metrik PSNR",        "data_range=255", "Sesuai kedalaman bit citra 8-bit"],
    ]
    param_table = Table(param_data, colWidths=[4.5*cm, 3*cm, 9*cm])
    param_table.setStyle(TableStyle([
        ("BACKGROUND",  (0,0), (-1,0),  BIRU_TUA),
        ("TEXTCOLOR",   (0,0), (-1,0),  PUTIH),
        ("FONTNAME",    (0,0), (-1,0),  "Helvetica-Bold"),
        ("FONTSIZE",    (0,0), (-1,-1), 9),
        ("ROWBACKGROUNDS", (0,1), (-1,-1),
         [colors.HexColor("#f0f4ff"), colors.HexColor("#ffffff")]),
        ("GRID",        (0,0), (-1,-1), 0.5, ABU_TERANG),
        ("BOX",         (0,0), (-1,-1), 1,   BIRU_MUDA),
        ("TOPPADDING",  (0,0), (-1,-1), 5),
        ("BOTTOMPADDING",(0,0),(-1,-1), 5),
        ("LEFTPADDING", (0,0), (-1,-1), 7),
    ]))
    story.append(param_table)
    story.append(Paragraph("Tabel 3. Parameter implementasi yang digunakan", S["caption"]))
    story.append(PageBreak())


    # ── 4. HASIL DAN ANALISIS ─────────────────────────────────────────
    story.append(Paragraph("4. Hasil dan Analisis", S["bab"]))

    story.append(Paragraph("4.1 Hasil Metrik Evaluasi Kuantitatif", S["subbab"]))
    story.append(Paragraph(
        "Tabel berikut merangkum hasil pengukuran metrik PSNR, SSIM, Mean, dan "
        "Standar Deviasi untuk semua citra dan kedua metode:", S["body"]))

    results_data = [
        ["Citra",           "Metode", "PSNR (dB)", "SSIM",   "Mean",   "Std Dev"],
        ["Portrait Gelap",  "HE",     "6.01",      "0.0888", "133.46", "72.41"],
        ["Portrait Gelap",  "CLAHE",  "21.57",     "0.6282", "41.32",  "19.49"],
        ["X-Ray Dada",      "HE",     "7.03",      "0.0781", "106.89", "80.66"],
        ["X-Ray Dada",      "CLAHE",  "22.45",     "0.5156", "27.10",  "32.02"],
        ["Landscape Malam", "HE",     "5.33",      "0.0602", "133.87", "74.82"],
        ["Landscape Malam", "CLAHE",  "25.38",     "0.6696", "26.49",  "11.75"],
    ]
    res_table = Table(results_data, colWidths=[4*cm, 2*cm, 2.5*cm, 2.5*cm, 2.5*cm, 2.5*cm])
    row_colors = []
    for i in range(1, len(results_data)):
        if results_data[i][1] == "HE":
            row_colors.append(colors.HexColor("#fff0f0"))
        else:
            row_colors.append(colors.HexColor("#f0fff8"))

    res_table.setStyle(TableStyle([
        ("BACKGROUND",  (0,0), (-1,0),  BIRU_TUA),
        ("TEXTCOLOR",   (0,0), (-1,0),  PUTIH),
        ("FONTNAME",    (0,0), (-1,0),  "Helvetica-Bold"),
        ("FONTSIZE",    (0,0), (-1,-1), 9),
        ("ALIGN",       (0,0), (-1,-1), "CENTER"),
        ("ALIGN",       (0,0), (0,-1),  "LEFT"),
        ("FONTNAME",    (1,1), (1,-1),  "Helvetica-Bold"),
        ("TEXTCOLOR",   (1,1), (1,6),   AKSEN_MERAH),
        ("TEXTCOLOR",   (1,2), (1,2),   AKSEN_HIJAU),
        ("TEXTCOLOR",   (1,4), (1,4),   AKSEN_HIJAU),
        ("TEXTCOLOR",   (1,6), (1,6),   AKSEN_HIJAU),
        ("GRID",        (0,0), (-1,-1), 0.5, ABU_TERANG),
        ("BOX",         (0,0), (-1,-1), 1.5, BIRU_MUDA),
        ("TOPPADDING",  (0,0), (-1,-1), 5),
        ("BOTTOMPADDING",(0,0),(-1,-1), 5),
        ("LEFTPADDING", (0,0), (-1,-1), 6),
        ("SPAN",        (0,1), (0,2)),
        ("SPAN",        (0,3), (0,4)),
        ("SPAN",        (0,5), (0,6)),
        ("ROWBACKGROUNDS", (0,1), (-1,-1),
         [colors.HexColor("#fff0f0"), colors.HexColor("#f0fff8")] * 3),
    ]))
    story.append(res_table)
    story.append(Paragraph("Tabel 4. Hasil metrik evaluasi kuantitatif semua eksperimen",
                            S["caption"]))

    # Sisipkan gambar bar chart
    bar_chart_path = os.path.join(RESULT_DIR, "metrics_bar_chart.png")
    if os.path.exists(bar_chart_path):
        img = Image(bar_chart_path, width=16*cm, height=6.5*cm)
        story.append(img)
        story.append(Paragraph(
            "Gambar 1. Bar chart perbandingan PSNR dan SSIM — HE vs CLAHE pada semua citra",
            S["caption"]))

    story.append(Paragraph("4.2 Analisis Per-Citra", S["subbab"]))

    analyses = [
        ("Portrait Gelap",
         "CLAHE menunjukkan keunggulan signifikan dengan PSNR 21.57 dB dibanding HE "
         "yang hanya 6.01 dB. Nilai SSIM HE yang sangat rendah (0.089) menunjukkan "
         "bahwa HE merusak struktur citra secara signifikan — terutama karena citra "
         "berwarna memiliki variasi intensitas yang kompleks. CLAHE berhasil "
         "meningkatkan keterbacaan detail wajah sambil mempertahankan keseimbangan "
         "warna dengan baik."),
        ("X-Ray Dada",
         "Pada citra medis grayscale, CLAHE kembali unggul dengan PSNR 22.45 dB vs "
         "7.03 dB. Hal ini sangat relevan secara klinis: HE cenderung over-enhance "
         "sehingga mengubah pola densitas jaringan yang kritis untuk diagnosis. "
         "CLAHE dengan clip limit 2.0 mampu menonjolkan tepi tulang dan struktur "
         "jaringan tanpa mengorbankan informasi diagnostik."),
        ("Landscape Malam",
         "Citra landscape malam menunjukkan gap terbesar: CLAHE mencapai 25.38 dB "
         "sementara HE hanya 5.33 dB. Standar deviasi HE (74.82) yang jauh lebih "
         "tinggi dari CLAHE (11.75) mengindikasikan HE menciptakan kontras artifisial "
         "yang berlebihan. CLAHE menghasilkan citra malam yang lebih natural dengan "
         "detail vegetasi dan refleksi air yang lebih terjaga."),
    ]
    for title, text in analyses:
        story.append(KeepTogether([
            Paragraph(f"• {title}", S["body_bold"]),
            Paragraph(text, S["body"]),
        ]))

    # Gambar comparison
    for fname, label in [
        ("comparison_Portrait_Gelap.png", "Gambar 2. Perbandingan HE vs CLAHE pada citra Portrait Gelap"),
        ("comparison_X-Ray_Dada.png",     "Gambar 3. Perbandingan HE vs CLAHE pada citra X-Ray Dada"),
        ("comparison_Landscape_Malam.png","Gambar 4. Perbandingan HE vs CLAHE pada citra Landscape Malam"),
    ]:
        fpath = os.path.join(RESULT_DIR, fname)
        if os.path.exists(fpath):
            story.append(Image(fpath, width=16*cm, height=9*cm))
            story.append(Paragraph(label, S["caption"]))

    story.append(Paragraph("4.3 Analisis Kelebihan dan Keterbatasan", S["subbab"]))
    kal_data = [
        ["",              "Kelebihan",                                           "Keterbatasan"],
        ["HE",
         "Sederhana, cepat, dan tidak memerlukan parameter tuning.",
         "Rentan over-enhancement dan amplifikasi noise; tidak cocok untuk citra berwarna kompleks."],
        ["CLAHE",
         "Lebih terkontrol, adaptif terhadap kondisi lokal, menghasilkan output yang lebih natural.",
         "Lebih lambat; memerlukan pemilihan parameter (clipLimit, tileSize) yang tepat."],
    ]
    kal_table = Table(kal_data, colWidths=[1.5*cm, 7*cm, 8*cm])
    kal_table.setStyle(TableStyle([
        ("BACKGROUND",  (0,0), (-1,0),  BIRU_TUA),
        ("TEXTCOLOR",   (0,0), (-1,0),  PUTIH),
        ("FONTNAME",    (0,0), (-1,0),  "Helvetica-Bold"),
        ("BACKGROUND",  (0,1), (0,1),   colors.HexColor("#fff0f0")),
        ("BACKGROUND",  (0,2), (0,2),   colors.HexColor("#f0fff8")),
        ("FONTNAME",    (0,1), (0,-1),  "Helvetica-Bold"),
        ("TEXTCOLOR",   (0,1), (0,1),   AKSEN_MERAH),
        ("TEXTCOLOR",   (0,2), (0,2),   AKSEN_HIJAU),
        ("FONTSIZE",    (0,0), (-1,-1), 9),
        ("GRID",        (0,0), (-1,-1), 0.5, ABU_TERANG),
        ("BOX",         (0,0), (-1,-1), 1,   BIRU_MUDA),
        ("VALIGN",      (0,0), (-1,-1), "MIDDLE"),
        ("TOPPADDING",  (0,0), (-1,-1), 6),
        ("BOTTOMPADDING",(0,0),(-1,-1), 6),
        ("LEFTPADDING", (0,0), (-1,-1), 8),
        ("ALIGN",       (0,0), (0,-1),  "CENTER"),
    ]))
    story.append(kal_table)
    story.append(Paragraph("Tabel 5. Kelebihan dan keterbatasan HE vs CLAHE", S["caption"]))
    story.append(PageBreak())


    # ── 5. KESIMPULAN ─────────────────────────────────────────────────
    story.append(Paragraph("5. Kesimpulan", S["bab"]))
    story.append(Paragraph(
        "Berdasarkan eksperimen yang telah dilakukan pada tiga jenis citra kontras "
        "rendah, dapat disimpulkan beberapa poin penting berikut:", S["body"]))

    conclusions = [
        "<b>CLAHE secara konsisten mengungguli HE</b> pada semua metrik kuantitatif (PSNR dan SSIM) untuk ketiga jenis citra yang diuji.",
        "<b>HE tidak cocok untuk citra berwarna kompleks</b> karena bekerja secara global dan dapat mengubah distribusi warna secara dramatis, menghasilkan artefak visual yang signifikan.",
        "<b>Mekanisme clip limit pada CLAHE</b> terbukti efektif dalam mengendalikan amplifikasi noise, sehingga struktur detail citra tetap terjaga — hal ini sangat krusial untuk aplikasi medis seperti X-ray.",
        "<b>Pendekatan adaptif CLAHE</b> (per-tile) menghasilkan peningkatan kontras yang lebih natural dan seragam dibandingkan HE yang bersifat global.",
        "<b>Potensi pengembangan ke depan</b> meliputi: (a) optimasi parameter CLAHE menggunakan metode pencarian otomatis, (b) kombinasi CLAHE dengan teknik denoising seperti Bilateral Filter untuk hasil yang lebih baik, dan (c) penerapan pada citra video secara real-time.",
    ]
    story.append(ListFlowable(
        [ListItem(Paragraph(c, S["body"]), leftIndent=15, bulletIndent=5,
                  value=i+1)
         for i, c in enumerate(conclusions)],
        bulletType='1',
    ))
    story.append(Spacer(1, 0.5*cm))


    # ── 6. DAFTAR PUSTAKA ─────────────────────────────────────────────
    story.append(Paragraph("6. Daftar Pustaka", S["bab"]))

    refs = [
        "[1] Zuiderveld, K. (1994). <i>Contrast Limited Adaptive Histogram Equalization.</i> "
        "In P. S. Heckbert (Ed.), Graphics Gems IV (pp. 474-485). Academic Press.",

        "[2] Gonzalez, R. C., & Woods, R. E. (2018). <i>Digital Image Processing</i> "
        "(4th ed.). Pearson Education.",

        "[3] Bradski, G., & Kaehler, A. (2008). <i>Learning OpenCV: Computer Vision "
        "with the OpenCV Library.</i> O'Reilly Media.",

        "[4] OpenCV Development Team. (2024). <i>OpenCV 4.x Documentation — "
        "cv2.createCLAHE.</i> Diakses dari https://docs.opencv.org/4.x/",

        "[5] Wang, Z., Bovik, A. C., Sheikh, H. R., & Simoncelli, E. P. (2004). "
        "Image quality assessment: From error visibility to structural similarity. "
        "<i>IEEE Transactions on Image Processing</i>, 13(4), 600-612.",

        "[6] Pizer, S. M., et al. (1987). Adaptive histogram equalization and its "
        "variations. <i>Computer Vision, Graphics, and Image Processing</i>, 39(3), 355-368.",
    ]
    for ref in refs:
        story.append(Paragraph(ref, S["pustaka"]))

    story.append(PageBreak())


    # ── 7. LAMPIRAN ───────────────────────────────────────────────────
    story.append(Paragraph("7. Lampiran", S["bab"]))
    story.append(Paragraph("Lampiran A — Ringkasan Metrik (Tabel Lengkap)", S["subbab"]))

    tbl_path = os.path.join(RESULT_DIR, "summary_metrics_table.png")
    if os.path.exists(tbl_path):
        story.append(Image(tbl_path, width=16*cm, height=5*cm))
        story.append(Paragraph("Gambar L1. Tabel ringkasan metrik evaluasi seluruh eksperimen",
                                S["caption"]))

    story.append(Paragraph("Lampiran B — Struktur Kode Program", S["subbab"]))
    story.append(Paragraph(
        "Kode program tersedia dalam file <b>main.py</b> dengan struktur sebagai berikut:",
        S["body"]))

    code_struct = [
        ["Fungsi / Modul",       "Deskripsi"],
        ["apply_he(channel)",    "Menerapkan HE global via cv2.equalizeHist()"],
        ["apply_clahe(channel)", "Menerapkan CLAHE dengan parameter configurable"],
        ["process_image(img)",   "Pipeline utama: konversi warna + enhancement"],
        ["calculate_metrics()",  "Menghitung PSNR, SSIM, Mean, Std Dev"],
        ["plot_comparison()",    "Visualisasi before/after + histogram berdampingan"],
        ["plot_metrics_bar()",   "Bar chart perbandingan metrik semua citra"],
        ["main()",               "Orkestrasi pipeline dari input → output"],
    ]
    code_table = Table(code_struct, colWidths=[6*cm, 10.5*cm])
    code_table.setStyle(TableStyle([
        ("BACKGROUND",  (0,0), (-1,0),  BIRU_TUA),
        ("TEXTCOLOR",   (0,0), (-1,0),  PUTIH),
        ("FONTNAME",    (0,0), (-1,0),  "Helvetica-Bold"),
        ("FONTNAME",    (0,1), (0,-1),  "Courier-Bold"),
        ("TEXTCOLOR",   (0,1), (0,-1),  BIRU_MUDA),
        ("FONTSIZE",    (0,0), (-1,-1), 9),
        ("ROWBACKGROUNDS", (0,1), (-1,-1),
         [colors.HexColor("#f0f4ff"), colors.HexColor("#ffffff")]),
        ("GRID",        (0,0), (-1,-1), 0.5, ABU_TERANG),
        ("BOX",         (0,0), (-1,-1), 1,   BIRU_MUDA),
        ("TOPPADDING",  (0,0), (-1,-1), 5),
        ("BOTTOMPADDING",(0,0),(-1,-1), 5),
        ("LEFTPADDING", (0,0), (-1,-1), 8),
    ]))
    story.append(code_table)
    story.append(Paragraph("Tabel L1. Struktur dan deskripsi fungsi dalam main.py",
                            S["caption"]))

    story.append(Spacer(1, 0.5*cm))
    story.append(Paragraph(
        "Instruksi menjalankan program tersedia dalam file <b>README.md</b>. "
        "Eksekusi dilakukan dengan perintah: <font name='Courier' size='9' color='#0f3460'>"
        "python main.py</font> dari direktori root project.",
        S["body"]))

    return story


# ══════════════════════════════════════════════
#  GENERATE PDF
# ══════════════════════════════════════════════
def generate_pdf():
    os.makedirs(RESULT_DIR, exist_ok=True)

    doc = SimpleDocTemplate(
        OUTPUT_PDF,
        pagesize=A4,
        topMargin=2.0*cm,
        bottomMargin=1.5*cm,
        leftMargin=2.0*cm,
        rightMargin=1.5*cm,
        title="Laporan Project Visi Komputer — HE vs CLAHE",
        author="Mahasiswa Visi Komputer 2025/2026",
        subject="Image Enhancement: Histogram Equalization vs CLAHE",
    )

    styles = build_styles()
    story  = build_story(styles)

    doc.build(story, canvasmaker=ReportCanvas)
    print(f"✅ Laporan PDF berhasil dibuat: {OUTPUT_PDF}")


if __name__ == "__main__":
    generate_pdf()
