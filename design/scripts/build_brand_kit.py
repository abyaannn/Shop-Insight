#!/usr/bin/env python3
"""
Build the official Shop Insight Brand Kit (Concept 1 — Folded Commerce Prism).

Generates pure-vector SVGs, 4x-supersampled transparent PNGs, web favicons
(.svg, .ico, apple-touch-icon.png), syncs design/assets/, and renders a studio
showcase board (brand_kit_showcase.png) for visual QA and documentation.
"""

from __future__ import annotations

import os
import xml.etree.ElementTree as ET
from PIL import Image, ImageDraw, ImageFont

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DESIGN_DIR = os.path.join(ROOT_DIR, "design")
KIT_DIR = os.path.join(DESIGN_DIR, "brand_kit")
SVG_DIR = os.path.join(KIT_DIR, "svg")
PNG_DIR = os.path.join(KIT_DIR, "png")
ASSETS_DIR = os.path.join(DESIGN_DIR, "assets")
ARTIFACT_DIR = os.environ.get("BRAND_KIT_ARTIFACT_DIR", "")

# Exact palette derived from approved Concept 1 ("Folded Commerce Prism")
PALETTE = {
    "light": {
        "primary": "#0F172A",   # Deep Ink Slate
        "accent": "#2563EB",    # Refined Royal Cobalt
        "word_insight": "#2563EB",
    },
    "dark": {
        "primary": "#FFFFFF",   # Crisp Pure White
        "accent": "#3B82F6",    # Bright Royal Blue (high contrast on #081326/#0B1F3A/#0F172A)
        "word_insight": "#60A5FA",
    },
}

FONT_STACK = "'Helvetica Neue', 'Inter', 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif"
HELVETICA_TTC = "/System/Library/Fonts/HelveticaNeue.ttc"
HELVETICA_BOLD_IDX = 1
HELVETICA_MED_IDX = 10


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return tuple(int(h[i : i + 2], 16) for i in (0, 2, 4))  # type: ignore[return-value]


# ==============================================================================
# PURE GEOMETRIC DEFINITION (400 x 400 icon viewBox, centered at x = 200)
# Derived symmetrically from concept_1_prism_bag.png with uniform 20px diagonal gap
# ==============================================================================

# Unified Dark Slate polygon (Handle + Left/Main Bag Body) with inner arch hole
DARK_OUTER_PTS: list[tuple[float, float]] = [
    (80.0, 100.0),
    (132.0, 100.0),
    (147.0, 42.0),
    (169.0, 20.0),
    (231.0, 20.0),
    (253.0, 42.0),
    (268.0, 100.0),
    (304.0, 100.0),
    (124.0, 262.0),
    (260.0, 380.0),
    (108.0, 380.0),
    (42.0, 312.0),
]

HANDLE_HOLE_PTS: list[tuple[float, float]] = [
    (162.0, 100.0),
    (172.0, 56.0),
    (183.0, 46.0),
    (217.0, 46.0),
    (228.0, 56.0),
    (238.0, 100.0),
]

# Royal Cobalt Right Folded Prism Facet (with crisp folded insight slit)
BLUE_PRISM_PTS: list[tuple[float, float]] = [
    (155.0, 262.0),
    (303.0, 129.0),
    (269.0, 266.0),
    (290.0, 271.0),
    (326.0, 134.0),
    (358.0, 312.0),
    (290.0, 380.0),
]


def pts_to_svg_subpath(pts: list[tuple[float, float]]) -> str:
    head = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    body = " ".join(f"L{x:.1f},{y:.1f}" for x, y in pts[1:])
    return f"{head} {body} Z"


def icon_svg_group(primary: str, accent: str, transform: str = "") -> str:
    dark_d = f"{pts_to_svg_subpath(DARK_OUTER_PTS)} {pts_to_svg_subpath(list(reversed(HANDLE_HOLE_PTS)))}"
    blue_d = pts_to_svg_subpath(BLUE_PRISM_PTS)
    t_attr = f' transform="{transform}"' if transform else ""
    return (
        f'  <g id="prism-bag-mark"{t_attr}>\n'
        f'    <path d="{dark_d}" fill="{primary}" fill-rule="evenodd"/>\n'
        f'    <path d="{blue_d}" fill="{accent}"/>\n'
        f"  </g>"
    )


def build_icon_svg(mode: str) -> str:
    c = PALETTE[mode]
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400" width="400" height="400" fill="none">\n'
        f'  <title>Shop Insight — Icon ({mode.title()})</title>\n'
        f"{icon_svg_group(c['primary'], c['accent'])}\n"
        "</svg>\n"
    )


def build_favicon_svg() -> str:
    c = PALETTE["dark"]
    # Scaled 0.72 centered inside 400x400 dark slate rounded tile (#0F172A)
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 400" width="400" height="400" fill="none">\n'
        "  <title>Shop Insight — Favicon</title>\n"
        '  <rect width="400" height="400" rx="88" fill="#0F172A"/>\n'
        f"{icon_svg_group(c['primary'], c['accent'], transform='translate(56 56) scale(0.72)')}\n"
        "</svg>\n"
    )


def build_stacked_svg(mode: str) -> str:
    c = PALETTE[mode]
    # 560x560 canvas: 316x316 icon centered at (122, 44) scale 0.79; text baseline at 474
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 560 560" width="560" height="560" fill="none">\n'
        f'  <title>Shop Insight — Stacked Logo ({mode.title()})</title>\n'
        f"{icon_svg_group(c['primary'], c['accent'], transform='translate(122 44) scale(0.79)')}\n"
        f'  <text x="280" y="474" text-anchor="middle" '
        f'font-family="{FONT_STACK}" font-size="84" letter-spacing="-1.6">\n'
        f'    <tspan font-weight="700" fill="{c["primary"]}">Shop</tspan>'
        f'<tspan font-weight="500" fill="{c["word_insight"]}"> Insight</tspan>\n'
        "  </text>\n"
        "</svg>\n"
    )


def build_horizontal_svg(mode: str) -> str:
    c = PALETTE[mode]
    # 720x180 canvas: 140x140 icon at (20, 20) scale 0.35 -> icon ends at x=145; wordmark starts cleanly at x=176
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 180" width="720" height="180" fill="none">\n'
        f'  <title>Shop Insight — Horizontal Navbar Logo ({mode.title()})</title>\n'
        f"{icon_svg_group(c['primary'], c['accent'], transform='translate(20 20) scale(0.35)')}\n"
        f'  <text x="176" y="119" '
        f'font-family="{FONT_STACK}" font-size="80" letter-spacing="-1.5">\n'
        f'    <tspan font-weight="700" fill="{c["primary"]}">Shop</tspan>'
        f'<tspan font-weight="500" fill="{c["word_insight"]}"> Insight</tspan>\n'
        "  </text>\n"
        "</svg>\n"
    )


# ==============================================================================
# 4x SUPERSAMPLED PNG & ICON RENDERING (EXACT VECTOR GEOMETRY PARITY)
# ==============================================================================

def draw_prism_mark(
    img: Image.Image,
    offset_x: float,
    offset_y: float,
    scale: float,
    primary_hex: str,
    accent_hex: str,
) -> None:
    """Draw the exact Folded Commerce Prism mark onto RGBA img with clean alpha cutout."""
    w, h = img.size
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    # Build alpha mask for dark outer + inner hole cutout cleanly
    mask = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(mask)
    outer_xy = [(offset_x + x * scale, offset_y + y * scale) for x, y in DARK_OUTER_PTS]
    hole_xy = [(offset_x + x * scale, offset_y + y * scale) for x, y in HANDLE_HOLE_PTS]
    md.polygon(outer_xy, fill=255)
    md.polygon(hole_xy, fill=0)

    pr, pg, pb = hex_to_rgb(primary_hex)
    solid_primary = Image.new("RGBA", (w, h), (pr, pg, pb, 255))
    layer.paste(solid_primary, (0, 0), mask)

    ld = ImageDraw.Draw(layer)
    ar, ag, ab = hex_to_rgb(accent_hex)
    blue_xy = [(offset_x + x * scale, offset_y + y * scale) for x, y in BLUE_PRISM_PTS]
    ld.polygon(blue_xy, fill=(ar, ag, ab, 255))

    img.alpha_composite(layer)


def render_wordmark(
    draw: ImageDraw.ImageDraw,
    x: float,
    y_top: float,
    font_size: int,
    primary_hex: str,
    insight_hex: str,
    *,
    center_x: float | None = None,
) -> None:
    f_bold = ImageFont.truetype(HELVETICA_TTC, font_size, index=HELVETICA_BOLD_IDX)
    f_med = ImageFont.truetype(HELVETICA_TTC, font_size, index=HELVETICA_MED_IDX)

    t1 = "Shop"
    t_sp = " "
    t2 = "Insight"

    w1 = draw.textlength(t1, font=f_bold)
    w_sp = max(font_size * 0.22, draw.textlength(t_sp, font=f_med))
    w2 = draw.textlength(t2, font=f_med)
    total_w = w1 + w_sp + w2

    start_x = (center_x - total_w / 2.0) if center_x is not None else x
    # Align optical baseline between Bold and Medium by using shared anchor="ls"
    # Estimate baseline cleanly via ascent metric
    asc_b, _ = f_bold.getmetrics()
    baseline_y = y_top + asc_b

    pr, pg, pb = hex_to_rgb(primary_hex)
    ir, ig, ib = hex_to_rgb(insight_hex)
    draw.text((start_x, baseline_y), t1, fill=(pr, pg, pb, 255), font=f_bold, anchor="ls")
    draw.text((start_x + w1 + w_sp, baseline_y), t2, fill=(ir, ig, ib, 255), font=f_med, anchor="ls")


def render_icon_png(mode: str, size: int = 1024) -> Image.Image:
    c = PALETTE[mode]
    ss = 4
    hi = Image.new("RGBA", (size * ss, size * ss), (0, 0, 0, 0))
    pad = size * ss * 0.08
    mark_scale = (size * ss - 2 * pad) / 400.0
    draw_prism_mark(hi, pad, pad, mark_scale, c["primary"], c["accent"])
    return hi.resize((size, size), Image.Resampling.LANCZOS)


def render_tile_icon_png(size: int) -> Image.Image:
    """App icon / favicon tile on solid #0F172A with crisp rounded corners."""
    c = PALETTE["dark"]
    ss = 4
    S = size * ss
    hi = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(hi)
    d.rounded_rectangle([0, 0, S - 1, S - 1], radius=int(round(S * 0.22)), fill=(15, 23, 42, 255))
    pad = S * 0.14
    mark_scale = (S - 2 * pad) / 400.0
    draw_prism_mark(hi, pad, pad, mark_scale, c["primary"], c["accent"])
    return hi.resize((size, size), Image.Resampling.LANCZOS)


def render_stacked_png(mode: str, size: int = 2048) -> Image.Image:
    c = PALETTE[mode]
    ss = 2
    S = size * ss
    hi = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    # Match 560x560 SVG proportions cleanly
    u = S / 560.0
    draw_prism_mark(hi, 122 * u, 44 * u, 0.79 * u, c["primary"], c["accent"])
    d = ImageDraw.Draw(hi)
    # y_top matching baseline y=474 in 560px box (~84px Helvetica Neue)
    f_size = int(round(84 * u))
    f_bold = ImageFont.truetype(HELVETICA_TTC, f_size, index=HELVETICA_BOLD_IDX)
    asc, _ = f_bold.getmetrics()
    y_top = 474 * u - asc
    render_wordmark(d, 0, y_top, f_size, c["primary"], c["word_insight"], center_x=280 * u)
    return hi.resize((size, size), Image.Resampling.LANCZOS)


def render_horizontal_png(mode: str, width: int = 2048) -> Image.Image:
    c = PALETTE[mode]
    height = int(round(width * (180 / 720)))
    ss = 2
    W, H = width * ss, height * ss
    hi = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    u = W / 720.0
    draw_prism_mark(hi, 20 * u, 20 * u, 0.35 * u, c["primary"], c["accent"])
    d = ImageDraw.Draw(hi)
    f_size = int(round(80 * u))
    f_bold = ImageFont.truetype(HELVETICA_TTC, f_size, index=HELVETICA_BOLD_IDX)
    asc, _ = f_bold.getmetrics()
    y_top = 119 * u - asc
    render_wordmark(d, 176 * u, y_top, f_size, c["primary"], c["word_insight"])
    return hi.resize((width, height), Image.Resampling.LANCZOS)


# ==============================================================================
# BRAND KIT SHOWCASE SHEET
# ==============================================================================

def build_showcase_board(
    stacked_light: Image.Image,
    stacked_dark: Image.Image,
    horiz_light: Image.Image,
    horiz_dark: Image.Image,
    tile_icon: Image.Image,
) -> Image.Image:
    W, H = 2400, 1460
    board = Image.new("RGB", (W, H), (241, 245, 249))  # #F1F5F9
    draw = ImageDraw.Draw(board)

    f_h1 = ImageFont.truetype(HELVETICA_TTC, 44, index=HELVETICA_BOLD_IDX)
    f_sub = ImageFont.truetype(HELVETICA_TTC, 24, index=0)
    f_lbl = ImageFont.truetype(HELVETICA_TTC, 22, index=HELVETICA_BOLD_IDX)
    f_cap = ImageFont.truetype(HELVETICA_TTC, 19, index=0)

    draw.text((72, 48), "Shop Insight — Brand Kit Resmi (Konsep 1: Folded Commerce Prism)", fill=(15, 23, 42), font=f_h1)
    draw.text((72, 106), "Aset vektor SVG, PNG transparan 2048 px, favicon multi-resolusi, & varian Dark/Light untuk Laravel dan PHKM 2027", fill=(71, 85, 105), font=f_sub)

    def paste_centered(im: Image.Image, box: tuple[int, int, int, int], pad: int = 44) -> None:
        bx0, by0, bx1, by1 = box
        mw, mh = (bx1 - bx0) - 2 * pad, (by1 - by0) - 2 * pad
        scale = min(mw / im.width, mh / im.height)
        nw, nh = max(1, int(round(im.width * scale))), max(1, int(round(im.height * scale)))
        resized = im.resize((nw, nh), Image.Resampling.LANCZOS)
        px = bx0 + ((bx1 - bx0) - nw) // 2
        py = by0 + ((by1 - by0) - nh) // 2
        board.paste(resized, (px, py), resized)

    # Row 1: Two Stacked Lockups (Light on #FFFFFF, Dark on #081326 PHKM Navy)
    c1 = (72, 172, 1172, 740)
    c2 = (1228, 172, 2328, 740)
    draw.rounded_rectangle(c1, radius=24, fill=(255, 255, 255), outline=(203, 213, 225), width=2)
    draw.rounded_rectangle(c2, radius=24, fill=(8, 19, 38), outline=(30, 58, 95), width=2)
    paste_centered(stacked_light, (c1[0], c1[1] + 24, c1[2], c1[3] - 48), pad=36)
    paste_centered(stacked_dark, (c2[0], c2[1] + 24, c2[2], c2[3] - 48), pad=36)
    draw.text((c1[0] + 28, c1[3] - 46), "PRIMARY STACKED — LIGHT MODE (#0F172A / #2563EB)", fill=(100, 116, 139), font=f_cap)
    draw.text((c2[0] + 28, c2[3] - 46), "PRIMARY STACKED — DARK NAVY (#FFFFFF / #3B82F6 / #60A5FA)", fill=(148, 163, 184), font=f_cap)

    # Row 2: Two Horizontal Navbar Lockups
    c3 = (72, 780, 1172, 1080)
    c4 = (1228, 780, 2328, 1080)
    draw.rounded_rectangle(c3, radius=24, fill=(255, 255, 255), outline=(203, 213, 225), width=2)
    draw.rounded_rectangle(c4, radius=24, fill=(11, 31, 58), outline=(30, 58, 95), width=2)
    paste_centered(horiz_light, (c3[0], c3[1] + 10, c3[2], c3[3] - 42), pad=46)
    paste_centered(horiz_dark, (c4[0], c4[1] + 10, c4[2], c4[3] - 42), pad=46)
    draw.text((c3[0] + 28, c3[3] - 44), "NAVBAR HORIZONTAL — LIGHT HEADER", fill=(100, 116, 139), font=f_cap)
    draw.text((c4[0] + 28, c4[3] - 44), "NAVBAR HORIZONTAL — DARK SIDEBAR / HEADER", fill=(148, 163, 184), font=f_cap)

    # Row 3 Left: Favicon & App Icon Scale Preview
    c5 = (72, 1120, 1172, 1396)
    draw.rounded_rectangle(c5, radius=24, fill=(255, 255, 255), outline=(203, 213, 225), width=2)
    draw.text((c5[0] + 28, c5[1] + 24), "APP ICON & FAVICON SCALE TEST", fill=(15, 23, 42), font=f_lbl)
    ix = c5[0] + 40
    for px_sz, lbl in [(160, "180 px"), (96, "64 px"), (64, "32 px"), (44, "16 px")]:
        t = tile_icon.resize((px_sz, px_sz), Image.Resampling.LANCZOS)
        iy = c5[1] + 74 + (160 - px_sz) // 2
        board.paste(t, (ix, iy), t)
        draw.text((ix, c5[3] - 38), lbl, fill=(71, 85, 105), font=f_cap)
        ix += px_sz + 76

    # Row 3 Right: Exact HEX Palette Tokens
    c6 = (1228, 1120, 2328, 1396)
    draw.rounded_rectangle(c6, radius=24, fill=(255, 255, 255), outline=(203, 213, 225), width=2)
    draw.text((c6[0] + 28, c6[1] + 24), "BRAND COLOR TOKENS", fill=(15, 23, 42), font=f_lbl)
    swatches = [
        ("#0F172A", "Ink Slate", "Primary Light"),
        ("#2563EB", "Royal Cobalt", "Accent Light"),
        ("#081326", "Deep Navy", "Dark Canvas"),
        ("#3B82F6", "Electric Royal", "Accent Dark"),
        ("#60A5FA", "Sky Accent", "Wordmark Dark"),
    ]
    sx = c6[0] + 28
    sw_w = 192
    f_hex = ImageFont.truetype(HELVETICA_TTC, 17, index=HELVETICA_MED_IDX)
    f_role = ImageFont.truetype(HELVETICA_TTC, 16, index=0)
    for hx, name, role in swatches:
        rgb = hex_to_rgb(hx)
        draw.rounded_rectangle([sx, c6[1] + 68, sx + sw_w, c6[1] + 174], radius=16, fill=rgb, outline=(203, 213, 225), width=1)
        draw.text((sx + 2, c6[1] + 186), name, fill=(15, 23, 42), font=f_lbl)
        draw.text((sx + 2, c6[1] + 214), hx, fill=(51, 65, 85), font=f_hex)
        draw.text((sx + 2, c6[1] + 236), role, fill=(100, 116, 139), font=f_role)
        sx += sw_w + 20

    return board


def main() -> None:
    os.makedirs(SVG_DIR, exist_ok=True)
    os.makedirs(PNG_DIR, exist_ok=True)
    os.makedirs(ASSETS_DIR, exist_ok=True)

    svg_specs = {
        "shop_insight_icon_light.svg": build_icon_svg("light"),
        "shop_insight_icon_dark.svg": build_icon_svg("dark"),
        "shop_insight_stacked_light.svg": build_stacked_svg("light"),
        "shop_insight_stacked_dark.svg": build_stacked_svg("dark"),
        "shop_insight_horizontal_light.svg": build_horizontal_svg("light"),
        "shop_insight_horizontal_dark.svg": build_horizontal_svg("dark"),
        "favicon.svg": build_favicon_svg(),
    }
    for fname, svg_src in svg_specs.items():
        ET.fromstring(svg_src.encode("utf-8"))  # XML well-formedness check
        out = os.path.join(SVG_DIR, fname)
        with open(out, "w", encoding="utf-8") as f:
            f.write(svg_src)
        print("Wrote SVG:", out)

    icon_light = render_icon_png("light", 1024)
    icon_dark = render_icon_png("dark", 1024)
    stacked_light = render_stacked_png("light", 2048)
    stacked_dark = render_stacked_png("dark", 2048)
    horiz_light = render_horizontal_png("light", 2048)
    horiz_dark = render_horizontal_png("dark", 2048)
    tile_180 = render_tile_icon_png(180)
    tile_256 = render_tile_icon_png(256)

    png_outputs = {
        "shop_insight_icon_light_1024.png": icon_light,
        "shop_insight_icon_dark_1024.png": icon_dark,
        "shop_insight_stacked_light_2048.png": stacked_light,
        "shop_insight_stacked_dark_2048.png": stacked_dark,
        "shop_insight_horizontal_light_2048.png": horiz_light,
        "shop_insight_horizontal_dark_2048.png": horiz_dark,
    }
    for fname, im in png_outputs.items():
        out = os.path.join(PNG_DIR, fname)
        im.save(out, "PNG")
        print("Wrote PNG:", out, im.size, im.mode)

    apple_out = os.path.join(KIT_DIR, "apple-touch-icon.png")
    tile_180.save(apple_out, "PNG")
    ico_out = os.path.join(KIT_DIR, "favicon.ico")
    tile_256.save(ico_out, format="ICO", sizes=[(16, 16), (32, 32), (48, 48), (64, 64)])
    print("Wrote Web Icons:", apple_out, ico_out)

    # Update official design/assets references for Shop Insight
    stacked_dark.save(os.path.join(ASSETS_DIR, "logo_shop_insight.png"), "PNG")
    stacked_light.save(os.path.join(ASSETS_DIR, "logo_shop_insight_light.png"), "PNG")
    print("Updated design/assets/logo_shop_insight.png & logo_shop_insight_light.png")

    board = build_showcase_board(stacked_light, stacked_dark, horiz_light, horiz_dark, tile_180)
    board_ws = os.path.join(KIT_DIR, "brand_kit_showcase.png")
    board.save(board_ws, "PNG")
    if ARTIFACT_DIR:
        os.makedirs(ARTIFACT_DIR, exist_ok=True)
        board_art = os.path.join(ARTIFACT_DIR, "shop_insight_brand_kit_showcase.png")
        board.save(board_art, "PNG")
    print("Wrote Showcase:", board_ws, board.size)


if __name__ == "__main__":
    main()
