#!/usr/bin/env python3
"""
Generate high-resolution (300 DPI) academic monochrome diagrams for Bab III:
1. Gambar 3.1 Desain Penelitian (gambar_3_1_desain_penelitian.png)
2. Gambar 3.2 Tahapan Penelitian (gambar_3_2_tahapan_penelitian.png)
"""

from __future__ import annotations

import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon

DOCS_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(DOCS_DIR, "diagrams")


def draw_box(
    ax,
    x: float,
    y: float,
    w: float,
    h: float,
    title: str,
    body_lines: list[str],
    *,
    fill: str = "#FFFFFF",
    header_fill: str = "#F0F0F0",
    rounding: float = 0.08,
    lw: float = 1.3,
) -> None:
    """Draw a crisp print-friendly titled academic block with subtle header band."""
    outer = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle=f"round,pad=0.02,rounding_size={rounding}",
        facecolor=fill,
        edgecolor="#111111",
        linewidth=lw,
        zorder=2,
    )
    ax.add_patch(outer)

    hh = min(0.46, h * 0.30)
    header = FancyBboxPatch(
        (x, y + h - hh),
        w,
        hh,
        boxstyle=f"round,pad=0.02,rounding_size={rounding}",
        facecolor=header_fill,
        edgecolor="#111111",
        linewidth=lw,
        zorder=3,
    )
    ax.add_patch(header)

    ax.text(
        x + w / 2,
        y + h - hh / 2,
        title,
        ha="center",
        va="center",
        fontsize=9.2,
        fontweight="bold",
        color="#111111",
        zorder=4,
    )
    body_text = "\n".join(body_lines)
    ax.text(
        x + w / 2,
        y + (h - hh) / 2,
        body_text,
        ha="center",
        va="center",
        fontsize=8.0,
        linespacing=1.35,
        color="#111111",
        zorder=4,
    )


def arrow(ax, x1: float, y1: float, x2: float, y2: float, lw: float = 1.4) -> None:
    ax.annotate(
        "",
        xy=(x2, y2),
        xytext=(x1, y1),
        arrowprops=dict(arrowstyle="-|>,head_width=0.25,head_length=0.45", lw=lw, color="#111111"),
        zorder=5,
    )


def generate_desain_penelitian(out_path: str) -> None:
    fig, ax = plt.subplots(figsize=(10.5, 5.2), dpi=300)
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FFFFFF")
    ax.set_xlim(0, 10.5)
    ax.set_ylim(0, 5.2)
    ax.axis("off")

    bw, bh = 2.95, 1.72
    xs = [0.25, 3.775, 7.30]
    y_top = 3.05
    y_bot = 0.45

    # Row 1: Left -> Right
    draw_box(
        ax, xs[0], y_top, bw, bh,
        "1. Input Data Mentah (24 Bulan)",
        [
            "Dataset Kaggle Marketplace ID",
            "Periode: Des 2023 – Nov 2025",
            "26.258 baris item mentah",
            "20.848 pesanan | 38 kategori",
        ],
    )
    draw_box(
        ax, xs[1], y_top, bw, bh,
        "2. Pembersihan & Sanitasi PII",
        [
            "Buang 32 kolom PII (Sep 2024)",
            "Pulihkan 1.980 pesanan tanpa tgl",
            "Filter 2.830 pesanan batal (13,57%)",
            "Hasil: 22.733 item aktif (44.783 unit)",
        ],
    )
    draw_box(
        ax, xs[2], y_top, bw, bh,
        "3. Panel Mingguan & Fitur",
        [
            "Top-10 kategori × 105 minggu",
            "11 fitur kalender, lag & shift(1)",
            "Transformasi target y' = ln(1 + y)",
            "97 minggu efektif = 970 observasi",
        ],
    )

    # Row 2: Right -> Left serpentine OR neat orthogonal drop to Left -> Right
    # Serpentine Right->Left looks super clean and avoids long diagonal crossings!
    draw_box(
        ax, xs[2], y_bot, bw, bh,
        "4. Pemodelan XGBoost (80:20)",
        [
            "Split kronologis: 780 latih / 190 uji",
            "XGBRegressor (n=150, depth=3)",
            "Shrinkage lr=0,05 | subsample=0,85",
            "Regularisasi L1=0,5 & L2=1,5",
        ],
    )
    draw_box(
        ax, xs[1], y_bot, bw, bh,
        "5. Evaluasi & Interpretabilitas",
        [
            "Prediksi balik max(0, exp(ŷ') − 1)",
            "Metrik uji: R², MAE, dan RMSE",
            "Analisis bobot Feature Importance",
            "Artefak: .joblib (~180 KB) & JSON",
        ],
    )
    draw_box(
        ax, xs[0], y_bot, bw, bh,
        "6. Hilirisasi Persediaan & Web",
        [
            "Proyeksi rekursif 4 minggu depan",
            "Kalkulator Restok + Safety Stock",
            "Buffer 5%–40% + Promo (+13%)",
            "Prototipe Streamlit \u2192 Web Laravel",
        ],
    )

    # Horizontal arrows Row 1 (1 -> 2 -> 3)
    arrow(ax, xs[0] + bw + 0.04, y_top + bh / 2, xs[1] - 0.04, y_top + bh / 2)
    arrow(ax, xs[1] + bw + 0.04, y_top + bh / 2, xs[2] - 0.04, y_top + bh / 2)

    # Down arrow Row 1 Block 3 -> Row 2 Block 4
    arrow(ax, xs[2] + bw / 2, y_top - 0.04, xs[2] + bw / 2, y_bot + bh + 0.04)

    # Horizontal arrows Row 2 (4 -> 5 -> 6)
    arrow(ax, xs[2] - 0.04, y_bot + bh / 2, xs[1] + bw + 0.04, y_bot + bh / 2)
    arrow(ax, xs[1] - 0.04, y_bot + bh / 2, xs[0] + bw + 0.04, y_bot + bh / 2)

    plt.tight_layout(pad=0.25)
    fig.savefig(out_path, dpi=300)
    plt.close(fig)


def draw_terminal(ax, cx: float, cy: float, w: float, h: float, text: str) -> None:
    box = FancyBboxPatch(
        (cx - w / 2, cy - h / 2),
        w,
        h,
        boxstyle=f"round,pad=0.02,rounding_size={h/2}",
        facecolor="#F0F0F0",
        edgecolor="#111111",
        linewidth=1.3,
        zorder=2,
    )
    ax.add_patch(box)
    ax.text(cx, cy, text, ha="center", va="center", fontsize=9.2, fontweight="bold", color="#111111", zorder=4)


def draw_proc(ax, cx: float, cy: float, w: float, h: float, lines: list[str]) -> None:
    box = FancyBboxPatch(
        (cx - w / 2, cy - h / 2),
        w,
        h,
        boxstyle="round,pad=0.02,rounding_size=0.06",
        facecolor="#FFFFFF",
        edgecolor="#111111",
        linewidth=1.25,
        zorder=2,
    )
    ax.add_patch(box)
    ax.text(cx, cy, "\n".join(lines), ha="center", va="center", fontsize=8.4, linespacing=1.3, color="#111111", zorder=4)


def draw_diamond(ax, cx: float, cy: float, w: float, h: float, text: str) -> None:
    pts = [(cx, cy + h / 2), (cx + w / 2, cy), (cx, cy - h / 2), (cx - w / 2, cy)]
    poly = Polygon(pts, closed=True, facecolor="#F7F7F7", edgecolor="#111111", linewidth=1.3, zorder=2)
    ax.add_patch(poly)
    ax.text(cx, cy, text, ha="center", va="center", fontsize=8.3, fontweight="bold", linespacing=1.25, color="#111111", zorder=4)


def generate_tahapan_penelitian(out_path: str) -> None:
    fig, ax = plt.subplots(figsize=(10.5, 6.0), dpi=300)
    fig.patch.set_facecolor("#FFFFFF")
    ax.set_facecolor("#FFFFFF")
    ax.set_xlim(0, 10.5)
    ax.set_ylim(0, 6.0)
    ax.axis("off")

    # Left column: 1..4 top-down; Right column: 5, Diamond, 6, 7, Selesai
    lx = 2.45
    rx = 7.45
    pw, ph = 3.9, 0.78

    draw_terminal(ax, lx, 5.50, 2.0, 0.44, "Mulai")
    draw_proc(ax, lx, 4.50, pw, ph, ["1. Identifikasi Masalah &", "Studi 15 Literatur (2022–2026)"])
    draw_proc(ax, lx, 3.35, pw, ph, ["2. Pengumpulan & Audit Data Mentah", "(26.258 Item, 20.848 Pesanan, 24 Bulan)"])
    draw_proc(ax, lx, 2.20, pw, ph, ["3. Pembersihan Data, Sanitasi 32 Kolom PII,", "Pemulihan 1.980 Pesanan & Panel Top-10"])
    draw_proc(ax, lx, 1.00, pw, ph, ["4. Rekayasa 11 Fitur Temporal shift(1)", "& Transformasi Target log1p (970 Obs)"])

    draw_proc(ax, rx, 5.15, pw, ph, ["5. Pelatihan & Evaluasi Kronologis 80:20", "XGBRegressor (R², MAE, RMSE)"])
    draw_diamond(ax, rx, 3.80, 2.9, 1.15, "Kinerja Model &\nGeneralisasi Memadai?")
    draw_proc(ax, rx, 2.45, pw, ph, ["6. Integrasi Proyeksi 4 Minggu, Restok", "(Safety Stock 5–40% + Promo 13%) & Web Laravel"])
    draw_proc(ax, rx, 1.35, pw, ph, ["7. Dokumentasi Proposal Penelitian,", "Uji Prototipe & Persiapan Sempro / PHKM"])
    draw_terminal(ax, rx, 0.42, 2.0, 0.44, "Selesai")

    # Left vertical arrows
    arrow(ax, lx, 5.26, lx, 4.93)
    arrow(ax, lx, 4.09, lx, 3.78)
    arrow(ax, lx, 2.94, lx, 2.63)
    arrow(ax, lx, 1.79, lx, 1.43)

    # Connector from Stage 4 bottom-left to Stage 5 top-right via center gutter
    cx_mid = 4.95
    ax.plot([lx + pw / 2 + 0.02, cx_mid, cx_mid], [1.00, 1.00, 5.15], color="#111111", lw=1.4, zorder=3)
    arrow(ax, cx_mid, 5.15, rx - pw / 2 - 0.04, 5.15)

    # Right vertical arrows
    arrow(ax, rx, 4.74, rx, 4.40)
    arrow(ax, rx, 3.20, rx, 2.88)
    ax.text(rx + 0.16, 3.04, "Ya", fontsize=8.4, fontweight="bold", color="#111111")
    arrow(ax, rx, 2.04, rx, 1.78)
    arrow(ax, rx, 0.94, rx, 0.67)

    # Feedback loop ("Tidak") from Diamond right tip back to Stage 5 right side
    fx = 9.75
    ax.plot([rx + 1.45, fx, fx], [3.80, 3.80, 5.15], color="#111111", lw=1.35, zorder=3)
    arrow(ax, fx, 5.15, rx + pw / 2 + 0.04, 5.15)
    ax.text(9.05, 3.92, "Tidak", fontsize=8.2, fontweight="bold", ha="center", color="#111111")
    ax.text(9.82, 4.48, "Penyetelan\nParameter\n& Fitur", fontsize=7.6, ha="left", va="center", color="#111111")

    plt.tight_layout(pad=0.25)
    fig.savefig(out_path, dpi=300)
    plt.close(fig)


def main() -> None:
    os.makedirs(OUT_DIR, exist_ok=True)
    p1 = os.path.join(OUT_DIR, "gambar_3_1_desain_penelitian.png")
    p2 = os.path.join(OUT_DIR, "gambar_3_2_tahapan_penelitian.png")
    generate_desain_penelitian(p1)
    generate_tahapan_penelitian(p2)
    print("Generated:", p1, os.path.getsize(p1))
    print("Generated:", p2, os.path.getsize(p2))


if __name__ == "__main__":
    main()
