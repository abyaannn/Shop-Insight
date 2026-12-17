#!/usr/bin/env python3
"""
Build complete UMB Individual Proposal Penelitian .docx on Template_Proposal_Penelitian_TI_2026.docx.

Covers Front Matter + Bab I + Bab II + Bab III + Bab IV + Daftar Pustaka + Lampiran skeleton:
- Fixes all 7 visual issues from the 64-page preview:
  1. Wraps long URLs cleanly inside Tabel 2.1 and wires all 15+19 URLs as real <w:hyperlink>s.
  2. Uses balanced 4-line title wrapping on Cover & Halaman Judul.
  3. Strips fake template ink signatures on Persetujuan/Pengesahan and fits Pengesahan on 1 page.
  4. Compacts Kata Pengantar cleanly onto 1 single page.
  5. Fixes section-break pPr ordering before BAB I and strips lastRenderedPageBreak (no blank page).
  6. Forces upright bold Caption runs (explicit <w:i w:val="0"/>) and resets SEQ Tabel/Gambar per chapter.
  7. Applies <w:keepLines/> on Daftar Pustaka entries so citations never split across pages.
- Embeds high-resolution custom Bab III diagrams (Gambar 3.1 & Gambar 3.2).
- Uses ZERO cell shading (<w:shd>) across all tables per user instruction.
"""

from __future__ import annotations

import os
import re
import zipfile
import xml.etree.ElementTree as ET
from copy import deepcopy
from PIL import Image

DOCS_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE_PATH = os.path.join(
    DOCS_DIR, "templates", "Template_Proposal_Penelitian_TI_2026.docx"
)
IMG_3_1_PATH = os.path.join(DOCS_DIR, "diagrams", "gambar_3_1_desain_penelitian.png")
IMG_3_2_PATH = os.path.join(DOCS_DIR, "diagrams", "gambar_3_2_tahapan_penelitian.png")
OUTPUT_DOCX_PATH = os.path.join(
    DOCS_DIR, "Proposal_Penelitian_Lengkap_BAB1_BAB4_Abyan_41523010196.docx"
)
OUTPUT_RIS_PATH = os.path.join(DOCS_DIR, "Referensi_Proposal_Abyan_APA7.ris")

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
WP_NS = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
PIC_NS = "http://schemas.openxmlformats.org/drawingml/2006/picture"
MC_NS = "http://schemas.openxmlformats.org/markup-compatibility/2006"
XML_NS = "http://www.w3.org/XML/1998/namespace"
RELS_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
HYPERLINK_REL_TYPE = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink"

JUDUL_COVER_MARKUP = (
    "PENGEMBANGAN MODEL PREDIKSI PENJUALAN\n"
    "MINGGUAN MULTI-KATEGORI <i>E-COMMERCE</i>\n"
    "BERBASIS <i>EXTREME GRADIENT BOOSTING</i>\n"
    "(XGBOOST) UNTUK PERENCANAAN PERSEDIAAN"
)
JUDUL_TITLE_CASE_MARKUP = (
    "Pengembangan Model Prediksi Penjualan Mingguan Multi-Kategori "
    "<i>E-Commerce</i> Berbasis <i>Extreme Gradient Boosting</i> (XGBoost) "
    "untuk Perencanaan Persediaan"
)
JUDUL_EN_UPPER = (
    "DEVELOPMENT OF A MULTI-CATEGORY WEEKLY E-COMMERCE SALES FORECASTING MODEL\n"
    "BASED ON EXTREME GRADIENT BOOSTING (XGBOOST) FOR INVENTORY PLANNING"
)

NAMA_UPPER = "ABYAN DAFFI APRIANSYAH"
NAMA_TITLE = "Abyan Daffi Apriansyah"
NIM = "41523010196"
TANGGAL_PLACEHOLDER = "Jakarta, Desember 2026"


def qname(ns: str, local: str) -> str:
    return f"{{{ns}}}{local}"


def wtag(local: str) -> str:
    return f"{{{W_NS}}}{local}"


def register_all_namespaces(xml_bytes: bytes) -> tuple[str, str]:
    text = xml_bytes.decode("utf-8")
    m = re.match(r"^(<\?xml[^>]*\?>\s*)?(<[a-zA-Z0-9_:-]+[^>]*>)", text, re.S)
    if not m:
        raise ValueError("Could not parse XML root opening tag")
    xml_decl = m.group(1) or '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
    open_tag = m.group(2)
    seen: dict[str, str] = {}
    for prefix, uri in re.findall(r'xmlns:([a-zA-Z0-9_-]+)="([^"]+)"', text):
        if prefix not in seen:
            seen[prefix] = uri
            ET.register_namespace(prefix, uri)
    for prefix, uri in (("wp", WP_NS), ("a", A_NS), ("pic", PIC_NS), ("r", R_NS), ("w", W_NS)):
        if prefix not in seen:
            ET.register_namespace(prefix, uri)
    return xml_decl, open_tag


def serialize_preserving_root(root: ET.Element, xml_decl: str, orig_open_tag: str) -> bytes:
    raw = ET.tostring(root, encoding="unicode")
    gt_idx = raw.find(">")
    if gt_idx == -1:
        raise ValueError("Invalid serialized XML root")
    if re.search(r"\bns\d+:", raw):
        bad = sorted(set(re.findall(r"\bns\d+:[a-zA-Z0-9_-]+", raw)))[:5]
        raise ValueError(f"Unregistered namespace prefixes found: {bad}")

    et_open_tag = raw[: gt_idx + 1]
    orig_ns = set(re.findall(r'xmlns:([a-zA-Z0-9_-]+)="[^"]+"', orig_open_tag))
    extra_ns = []
    for prefix, uri in re.findall(r'xmlns:([a-zA-Z0-9_-]+)="([^"]+)"', et_open_tag):
        if prefix not in orig_ns:
            extra_ns.append(f'xmlns:{prefix}="{uri}"')

    merged_open = orig_open_tag
    if extra_ns:
        merged_open = orig_open_tag[:-1] + " " + " ".join(extra_ns) + ">"

    rebuilt = xml_decl.rstrip("\r\n") + "\r\n" + merged_open + raw[gt_idx + 1 :]
    return rebuilt.encode("utf-8")


def el_text(el: ET.Element) -> str:
    return "".join(t.text or "" for t in el.findall(f".//{wtag('t')}")).strip()


class HyperlinkRegistry:
    """Manage unique external hyperlink Relationship IDs for word/_rels/document.xml.rels."""

    def __init__(self, start_id: int = 101) -> None:
        self._next_id = start_id
        self.url_to_rid: dict[str, str] = {}

    def register(self, url: str) -> str:
        if url not in self.url_to_rid:
            self.url_to_rid[url] = f"rId{self._next_id}"
            self._next_id += 1
        return self.url_to_rid[url]


def make_rPr(
    size_half_pt: int = 24,
    bold: bool = False,
    italic: bool = False,
    color: str = "000000",
    vert_align: str | None = None,
    explicit_no_italic: bool = False,
) -> ET.Element:
    rPr = ET.Element(wtag("rPr"))
    rFonts = ET.SubElement(rPr, wtag("rFonts"))
    rFonts.set(wtag("ascii"), "Times New Roman")
    rFonts.set(wtag("eastAsia"), "Times New Roman")
    rFonts.set(wtag("hAnsi"), "Times New Roman")
    rFonts.set(wtag("cs"), "Times New Roman")
    if bold:
        ET.SubElement(rPr, wtag("b"))
        ET.SubElement(rPr, wtag("bCs"))
    if italic:
        ET.SubElement(rPr, wtag("i"))
        ET.SubElement(rPr, wtag("iCs"))
    elif explicit_no_italic:
        i_el = ET.SubElement(rPr, wtag("i"))
        i_el.set(wtag("val"), "0")
        ics_el = ET.SubElement(rPr, wtag("iCs"))
        ics_el.set(wtag("val"), "0")
    if color:
        col = ET.SubElement(rPr, wtag("color"))
        col.set(wtag("val"), color)
    sz = ET.SubElement(rPr, wtag("sz"))
    sz.set(wtag("val"), str(size_half_pt))
    szCs = ET.SubElement(rPr, wtag("szCs"))
    szCs.set(wtag("val"), str(size_half_pt))
    if vert_align in ("subscript", "superscript"):
        va = ET.SubElement(rPr, wtag("vertAlign"))
        va.set(wtag("val"), vert_align)
    return rPr


def add_inline_runs(
    p: ET.Element,
    markup_text: str,
    size_half_pt: int = 24,
    base_bold: bool = False,
    base_italic: bool = False,
    color: str = "000000",
    explicit_no_italic: bool = False,
    link_registry: HyperlinkRegistry | None = None,
) -> None:
    """Parse <i>, <b>, <sub>, <sup>, <a href="...">, and newlines into OOXML runs."""
    token_re = re.compile(r'(<a href="[^"]+">|</a>|</?(?:i|b|sub|sup)>|\n)')
    pos = 0
    bold_cnt = 1 if base_bold else 0
    ital_cnt = 1 if base_italic else 0
    sub_cnt = 0
    sup_cnt = 0
    active_container: ET.Element = p

    def emit_text(chunk: str) -> None:
        if not chunk:
            return
        r = ET.SubElement(active_container, wtag("r"))
        va = "subscript" if sub_cnt > 0 else ("superscript" if sup_cnt > 0 else None)
        r.append(
            make_rPr(
                size_half_pt=size_half_pt,
                bold=(bold_cnt > 0),
                italic=(ital_cnt > 0),
                color=color,
                vert_align=va,
                explicit_no_italic=(explicit_no_italic and ital_cnt == 0),
            )
        )
        t = ET.SubElement(r, wtag("t"))
        t.set(f"{{{XML_NS}}}space", "preserve")
        t.text = chunk

    for m in token_re.finditer(markup_text):
        if m.start() > pos:
            emit_text(markup_text[pos : m.start()])
        tok = m.group(1)
        if tok == "\n":
            r = ET.SubElement(active_container, wtag("r"))
            r.append(
                make_rPr(
                    size_half_pt=size_half_pt,
                    bold=(bold_cnt > 0),
                    italic=(ital_cnt > 0),
                    color=color,
                    explicit_no_italic=(explicit_no_italic and ital_cnt == 0),
                )
            )
            ET.SubElement(r, wtag("br"))
        elif tok.startswith('<a href="'):
            url = tok[9:-2]
            if link_registry is None:
                raise ValueError("HyperlinkRegistry required to parse <a href=...>")
            rid = link_registry.register(url)
            hl = ET.SubElement(p, wtag("hyperlink"))
            hl.set(qname(R_NS, "id"), rid)
            hl.set(wtag("history"), "1")
            active_container = hl
        elif tok == "</a>":
            active_container = p
        elif tok == "<i>":
            ital_cnt += 1
        elif tok == "</i>":
            ital_cnt = max(0, ital_cnt - 1)
        elif tok == "<b>":
            bold_cnt += 1
        elif tok == "</b>":
            bold_cnt = max(0, bold_cnt - 1)
        elif tok == "<sub>":
            sub_cnt += 1
        elif tok == "</sub>":
            sub_cnt = max(0, sub_cnt - 1)
        elif tok == "<sup>":
            sup_cnt += 1
        elif tok == "</sup>":
            sup_cnt = max(0, sup_cnt - 1)
        pos = m.end()
    if pos < len(markup_text):
        emit_text(markup_text[pos:])


def make_p(
    markup_text: str = "",
    *,
    style: str | None = None,
    jc: str = "both",
    size_half_pt: int = 24,
    bold: bool = False,
    italic: bool = False,
    color: str = "000000",
    line: int = 360,
    before: int | None = None,
    after: int | None = 120,
    first_line: int | None = None,
    left_indent: int | None = None,
    hanging: int | None = None,
    keep_next: bool = False,
    keep_lines: bool = False,
    page_break_before: bool = False,
    suppress_auto_hyphens: bool = False,
    num_id: int | None = None,
    ilvl: int = 0,
    widow_control: bool | None = None,
    explicit_no_italic: bool = False,
    link_registry: HyperlinkRegistry | None = None,
) -> ET.Element:
    p = ET.Element(wtag("p"))
    pPr = ET.SubElement(p, wtag("pPr"))
    if style:
        ps = ET.SubElement(pPr, wtag("pStyle"))
        ps.set(wtag("val"), style)
    if keep_next:
        ET.SubElement(pPr, wtag("keepNext"))
    if keep_lines:
        ET.SubElement(pPr, wtag("keepLines"))
    if page_break_before:
        ET.SubElement(pPr, wtag("pageBreakBefore"))
    if widow_control is False:
        wc = ET.SubElement(pPr, wtag("widowControl"))
        wc.set(wtag("val"), "0")
    if num_id is not None:
        numPr = ET.SubElement(pPr, wtag("numPr"))
        il = ET.SubElement(numPr, wtag("ilvl"))
        il.set(wtag("val"), str(ilvl))
        ni = ET.SubElement(numPr, wtag("numId"))
        ni.set(wtag("val"), str(num_id))
    if suppress_auto_hyphens:
        ET.SubElement(pPr, wtag("suppressAutoHyphens"))

    sp = ET.SubElement(pPr, wtag("spacing"))
    if before is not None:
        sp.set(wtag("before"), str(before))
    if after is not None:
        sp.set(wtag("after"), str(after))
    sp.set(wtag("line"), str(line))
    sp.set(wtag("lineRule"), "auto")

    if any(v is not None for v in (first_line, left_indent, hanging)):
        ind = ET.SubElement(pPr, wtag("ind"))
        if left_indent is not None:
            ind.set(wtag("left"), str(left_indent))
        if hanging is not None:
            ind.set(wtag("hanging"), str(hanging))
        if first_line is not None:
            ind.set(wtag("firstLine"), str(first_line))

    if jc:
        j = ET.SubElement(pPr, wtag("jc"))
        j.set(wtag("val"), jc)

    pPr.append(
        make_rPr(
            size_half_pt=size_half_pt,
            bold=bold,
            italic=italic,
            color=color,
            explicit_no_italic=explicit_no_italic,
        )
    )

    if markup_text:
        add_inline_runs(
            p,
            markup_text,
            size_half_pt=size_half_pt,
            base_bold=bold,
            base_italic=italic,
            color=color,
            explicit_no_italic=explicit_no_italic,
            link_registry=link_registry,
        )
    return p


def make_body_p(
    text: str, *, first_line: int | None = 720, before: int | None = None, after: int = 120
) -> ET.Element:
    return make_p(text, jc="both", size_half_pt=24, line=360, before=before, after=after, first_line=first_line)


def make_indented_desc_p(text: str, left_indent: int = 426, after: int = 100) -> ET.Element:
    return make_p(text, jc="both", size_half_pt=24, line=360, after=after, left_indent=left_indent)


def make_template_list_p(
    markup_text: str,
    *,
    num_id: int,
    ilvl: int = 0,
    left_indent: int = 426,
    hanging: int = 426,
    after: int = 100,
    bold: bool = False,
    keep_next: bool = False,
    line: int = 360,
) -> ET.Element:
    return make_p(
        markup_text,
        style="ListParagraph",
        jc="both",
        size_half_pt=24,
        bold=bold,
        line=line,
        after=after,
        left_indent=left_indent,
        hanging=hanging,
        keep_next=keep_next,
        num_id=num_id,
        ilvl=ilvl,
    )


def make_h3_bab2(title_text: str) -> ET.Element:
    return make_p(
        title_text,
        style="Heading3",
        jc="both",
        size_half_pt=24,
        bold=True,
        color="000000",
        line=360,
        before=160,
        after=80,
        left_indent=720,
        hanging=720,
        keep_next=True,
        keep_lines=True,
        num_id=7,
        ilvl=2,
    )


def make_equation_table(formula_markup: str, eq_number: str, *, after: int = 120) -> ET.Element:
    col_widths = [800, 6332, 800]
    tbl = ET.Element(wtag("tbl"))
    tblPr = ET.SubElement(tbl, wtag("tblPr"))
    tblW = ET.SubElement(tblPr, wtag("tblW"))
    tblW.set(wtag("w"), str(sum(col_widths)))
    tblW.set(wtag("type"), "dxa")
    jc = ET.SubElement(tblPr, wtag("jc"))
    jc.set(wtag("val"), "center")

    borders = ET.SubElement(tblPr, wtag("tblBorders"))
    for bname in ("top", "left", "bottom", "right", "insideH", "insideV"):
        b = ET.SubElement(borders, wtag(bname))
        b.set(wtag("val"), "none")
        b.set(wtag("sz"), "0")
        b.set(wtag("space"), "0")
        b.set(wtag("color"), "auto")

    layout = ET.SubElement(tblPr, wtag("tblLayout"))
    layout.set(wtag("type"), "fixed")

    tblGrid = ET.SubElement(tbl, wtag("tblGrid"))
    for w in col_widths:
        gc = ET.SubElement(tblGrid, wtag("gridCol"))
        gc.set(wtag("w"), str(w))

    tr = ET.SubElement(tbl, wtag("tr"))
    trPr = ET.SubElement(tr, wtag("trPr"))
    ET.SubElement(trPr, wtag("cantSplit"))

    for w, (txt, align) in zip(col_widths, [("", "left"), (formula_markup, "center"), (eq_number, "right")]):
        tc = ET.SubElement(tr, wtag("tc"))
        tcPr = ET.SubElement(tc, wtag("tcPr"))
        tcW = ET.SubElement(tcPr, wtag("tcW"))
        tcW.set(wtag("w"), str(w))
        tcW.set(wtag("type"), "dxa")
        tcMar = ET.SubElement(tcPr, wtag("tcMar"))
        for mname, mval in (("top", "50"), ("bottom", "50"), ("left", "20"), ("right", "20")):
            m = ET.SubElement(tcMar, wtag(mname))
            m.set(wtag("w"), mval)
            m.set(wtag("type"), "dxa")
        va = ET.SubElement(tcPr, wtag("vAlign"))
        va.set(wtag("val"), "center")
        tc.append(
            make_p(
                txt,
                jc=align,
                size_half_pt=24,
                color="000000",
                line=300,
                before=0,
                after=after if txt == eq_number else 0,
                keep_next=True,
            )
        )
    return tbl


def make_seq_caption_p(
    kind: str,
    chapter_num: int,
    seq_display: str,
    title_markup: str,
    *,
    bookmark_id: str,
    bookmark_name: str,
    reset_to_one: bool = False,
    keep_next: bool = True,
) -> ET.Element:
    """
    Create upright bold Caption paragraph with SEQ field ('Tabel' or 'Gambar').
    Uses '\\r 1' on the first item of a chapter so Word never carries over prior chapter counts.
    """
    p = ET.Element(wtag("p"))
    pPr = ET.SubElement(p, wtag("pPr"))
    ps = ET.SubElement(pPr, wtag("pStyle"))
    ps.set(wtag("val"), "Caption")
    if keep_next:
        ET.SubElement(pPr, wtag("keepNext"))
    sp = ET.SubElement(pPr, wtag("spacing"))
    sp.set(wtag("before"), "120")
    sp.set(wtag("after"), "120")
    sp.set(wtag("line"), "360")
    sp.set(wtag("lineRule"), "auto")
    jc = ET.SubElement(pPr, wtag("jc"))
    jc.set(wtag("val"), "center")
    pPr.append(make_rPr(size_half_pt=24, bold=True, italic=False, color="000000", explicit_no_italic=True))

    bs = ET.SubElement(p, wtag("bookmarkStart"))
    bs.set(wtag("id"), bookmark_id)
    bs.set(wtag("name"), bookmark_name)

    add_inline_runs(
        p, f"{kind} {chapter_num}.", size_half_pt=24, base_bold=True, color="000000", explicit_no_italic=True
    )

    r_beg = ET.SubElement(p, wtag("r"))
    r_beg.append(make_rPr(size_half_pt=24, bold=True, color="000000", explicit_no_italic=True))
    ET.SubElement(r_beg, wtag("fldChar")).set(wtag("fldCharType"), "begin")

    r_inst = ET.SubElement(p, wtag("r"))
    r_inst.append(make_rPr(size_half_pt=24, bold=True, color="000000", explicit_no_italic=True))
    it = ET.SubElement(r_inst, wtag("instrText"))
    it.set(f"{{{XML_NS}}}space", "preserve")
    reset_flag = " \\r 1" if reset_to_one else ""
    it.text = f" SEQ {kind} \\* ARABIC{reset_flag} "

    r_sep = ET.SubElement(p, wtag("r"))
    r_sep.append(make_rPr(size_half_pt=24, bold=True, color="000000", explicit_no_italic=True))
    ET.SubElement(r_sep, wtag("fldChar")).set(wtag("fldCharType"), "separate")

    r_val = ET.SubElement(p, wtag("r"))
    r_val.append(make_rPr(size_half_pt=24, bold=True, color="000000", explicit_no_italic=True))
    ET.SubElement(r_val, wtag("t")).text = seq_display

    r_end = ET.SubElement(p, wtag("r"))
    r_end.append(make_rPr(size_half_pt=24, bold=True, color="000000", explicit_no_italic=True))
    ET.SubElement(r_end, wtag("fldChar")).set(wtag("fldCharType"), "end")

    add_inline_runs(
        p, f" {title_markup}", size_half_pt=24, base_bold=True, color="000000", explicit_no_italic=True
    )

    be = ET.SubElement(p, wtag("bookmarkEnd"))
    be.set(wtag("id"), bookmark_id)
    return p


def make_inline_image_p(
    r_id: str,
    doc_pr_id: int,
    img_name: str,
    png_path: str,
    *,
    width_cm: float = 13.8,
) -> ET.Element:
    """Create centered inline PNG graphic paragraph with proportional aspect ratio."""
    with Image.open(png_path) as im:
        w_px, h_px = im.size
    cx_emu = int(round(width_cm * 360000))
    cy_emu = int(round(cx_emu * (h_px / w_px)))

    p = ET.Element(wtag("p"))
    pPr = ET.SubElement(p, wtag("pPr"))
    ET.SubElement(pPr, wtag("keepNext"))
    sp = ET.SubElement(pPr, wtag("spacing"))
    sp.set(wtag("before"), "120")
    sp.set(wtag("after"), "60")
    sp.set(wtag("line"), "240")
    sp.set(wtag("lineRule"), "auto")
    ET.SubElement(pPr, wtag("jc")).set(wtag("val"), "center")

    r = ET.SubElement(p, wtag("r"))
    rPr = ET.SubElement(r, wtag("rPr"))
    ET.SubElement(rPr, wtag("noProof"))

    drawing = ET.SubElement(r, wtag("drawing"))
    inline = ET.SubElement(drawing, qname(WP_NS, "inline"))
    for k in ("distT", "distB", "distL", "distR"):
        inline.set(k, "0")

    ext = ET.SubElement(inline, qname(WP_NS, "extent"))
    ext.set("cx", str(cx_emu))
    ext.set("cy", str(cy_emu))

    eff = ET.SubElement(inline, qname(WP_NS, "effectExtent"))
    for k in ("l", "t", "r", "b"):
        eff.set(k, "0")

    docPr = ET.SubElement(inline, qname(WP_NS, "docPr"))
    docPr.set("id", str(doc_pr_id))
    docPr.set("name", img_name)

    cNvGfp = ET.SubElement(inline, qname(WP_NS, "cNvGraphicFramePr"))
    ET.SubElement(cNvGfp, qname(A_NS, "graphicFrameLocks")).set("noChangeAspect", "1")

    graphic = ET.SubElement(inline, qname(A_NS, "graphic"))
    gData = ET.SubElement(graphic, qname(A_NS, "graphicData"))
    gData.set("uri", PIC_NS)

    pic = ET.SubElement(gData, qname(PIC_NS, "pic"))
    nvPicPr = ET.SubElement(pic, qname(PIC_NS, "nvPicPr"))
    cNvPr = ET.SubElement(nvPicPr, qname(PIC_NS, "cNvPr"))
    cNvPr.set("id", str(doc_pr_id))
    cNvPr.set("name", img_name)
    ET.SubElement(nvPicPr, qname(PIC_NS, "cNvPicPr"))

    blipFill = ET.SubElement(pic, qname(PIC_NS, "blipFill"))
    blip = ET.SubElement(blipFill, qname(A_NS, "blip"))
    blip.set(qname(R_NS, "embed"), r_id)
    stretch = ET.SubElement(blipFill, qname(A_NS, "stretch"))
    ET.SubElement(stretch, qname(A_NS, "fillRect"))

    spPr = ET.SubElement(pic, qname(PIC_NS, "spPr"))
    xfrm = ET.SubElement(spPr, qname(A_NS, "xfrm"))
    off = ET.SubElement(xfrm, qname(A_NS, "off"))
    off.set("x", "0")
    off.set("y", "0")
    a_ext = ET.SubElement(xfrm, qname(A_NS, "ext"))
    a_ext.set("cx", str(cx_emu))
    a_ext.set("cy", str(cy_emu))
    prstGeom = ET.SubElement(spPr, qname(A_NS, "prstGeom"))
    prstGeom.set("prst", "rect")
    ET.SubElement(prstGeom, qname(A_NS, "avLst"))

    return p


def _init_bordered_table(col_widths: list[int]) -> ET.Element:
    tbl = ET.Element(wtag("tbl"))
    tblPr = ET.SubElement(tbl, wtag("tblPr"))
    tblW = ET.SubElement(tblPr, wtag("tblW"))
    tblW.set(wtag("w"), str(sum(col_widths)))
    tblW.set(wtag("type"), "dxa")
    ET.SubElement(tblPr, wtag("jc")).set(wtag("val"), "center")

    borders = ET.SubElement(tblPr, wtag("tblBorders"))
    for bname in ("top", "left", "bottom", "right", "insideH", "insideV"):
        b = ET.SubElement(borders, wtag(bname))
        b.set(wtag("val"), "single")
        b.set(wtag("sz"), "4")
        b.set(wtag("space"), "0")
        b.set(wtag("color"), "000000")

    ET.SubElement(tblPr, wtag("tblLayout")).set(wtag("type"), "fixed")

    tblGrid = ET.SubElement(tbl, wtag("tblGrid"))
    for w in col_widths:
        ET.SubElement(tblGrid, wtag("gridCol")).set(wtag("w"), str(w))
    return tbl


def format_url_link_markup(url: str, max_line_len: int = 48) -> str:
    """Wrap long URLs cleanly at a '/' boundary inside fixed-width cells while keeping clickable href."""
    display = url
    if len(url) > max_line_len:
        # Pick the last '/' before max_line_len (after 'https://domain/')
        split_at = url.rfind("/", 8, max_line_len + 1)
        if split_at == -1:
            split_at = url.find("/", 8)
        if split_at != -1 and split_at < len(url) - 1:
            display = url[: split_at + 1] + "\n" + url[split_at + 1 :]
    return f'<a href="{url}">{display}</a>'


def make_plain_tabel_2_1(articles: list[dict[str, str]], link_registry: HyperlinkRegistry) -> ET.Element:
    col_widths = [2400, 5532]  # total 7932 dxa
    tbl = _init_bordered_table(col_widths)
    fields = [
        ("No", "no"),
        ("Judul Artikel", "judul"),
        ("Topik", "topik"),
        ("Data", "data"),
        ("Metode/Algoritma", "metode"),
        ("Abstrak", "abstrak"),
        ("Hasil", "hasil"),
        ("Kesimpulan", "kesimpulan"),
        ("Penulis", "penulis"),
        ("Nama Jurnal, Volume, Nomor, Tahun", "jurnal"),
        ("Ulasan Artikel", "ulasan"),
        ("Link URL Jurnal", "url"),
    ]

    for a_idx, art in enumerate(articles):
        is_last_article = a_idx == len(articles) - 1
        for f_idx, (label, key) in enumerate(fields):
            is_no_row = key == "no"
            is_last_row = is_last_article and (f_idx == len(fields) - 1)
            keep_with_next_row = (key in ("no", "judul")) or (not is_no_row and f_idx < len(fields) - 1)
            if is_last_row:
                keep_with_next_row = False

            tr = ET.SubElement(tbl, wtag("tr"))
            trPr = ET.SubElement(tr, wtag("trPr"))
            ET.SubElement(trPr, wtag("cantSplit"))

            val = format_url_link_markup(art[key]) if key == "url" else art[key]
            for c_idx, cell_txt in enumerate((label, val)):
                tc = ET.SubElement(tr, wtag("tc"))
                tcPr = ET.SubElement(tc, wtag("tcPr"))
                tcW = ET.SubElement(tcPr, wtag("tcW"))
                tcW.set(wtag("w"), str(col_widths[c_idx]))
                tcW.set(wtag("type"), "dxa")

                tcMar = ET.SubElement(tcPr, wtag("tcMar"))
                for mname, mval in (("top", "50"), ("bottom", "50"), ("left", "80"), ("right", "80")):
                    m = ET.SubElement(tcMar, wtag(mname))
                    m.set(wtag("w"), mval)
                    m.set(wtag("type"), "dxa")

                ET.SubElement(tcPr, wtag("vAlign")).set(wtag("val"), "center" if is_no_row else "top")

                tc.append(
                    make_p(
                        cell_txt,
                        jc="left",
                        size_half_pt=20,
                        bold=(is_no_row or c_idx == 0),
                        color="000000",
                        line=240,
                        before=0,
                        after=0,
                        keep_next=keep_with_next_row,
                        suppress_auto_hyphens=(key != "url"),
                        link_registry=link_registry,
                    )
                )
    return tbl


def make_plain_grid_table(
    headers: list[str],
    rows: list[list[str]],
    col_widths: list[int],
    center_cols: set[int] | None = None,
    *,
    size_half_pt: int = 20,
    line: int = 240,
) -> ET.Element:
    center_cols = center_cols or set()
    tbl = _init_bordered_table(col_widths)

    def append_row(cells: list[str], is_header: bool) -> None:
        tr = ET.SubElement(tbl, wtag("tr"))
        trPr = ET.SubElement(tr, wtag("trPr"))
        if is_header:
            ET.SubElement(trPr, wtag("tblHeader"))
        ET.SubElement(trPr, wtag("cantSplit"))
        for c_idx, cell_text in enumerate(cells):
            tc = ET.SubElement(tr, wtag("tc"))
            tcPr = ET.SubElement(tc, wtag("tcPr"))
            tcW = ET.SubElement(tcPr, wtag("tcW"))
            tcW.set(wtag("w"), str(col_widths[c_idx]))
            tcW.set(wtag("type"), "dxa")
            tcMar = ET.SubElement(tcPr, wtag("tcMar"))
            for mname, mval in (("top", "55"), ("bottom", "55"), ("left", "80"), ("right", "80")):
                m = ET.SubElement(tcMar, wtag(mname))
                m.set(wtag("w"), mval)
                m.set(wtag("type"), "dxa")
            ET.SubElement(tcPr, wtag("vAlign")).set(wtag("val"), "center" if is_header else "top")
            align = "center" if (is_header or c_idx in center_cols) else "left"
            tc.append(
                make_p(
                    cell_text,
                    jc=align,
                    size_half_pt=size_half_pt,
                    bold=is_header,
                    color="000000",
                    line=line,
                    before=0,
                    after=0,
                    keep_next=is_header,
                    suppress_auto_hyphens=True,
                )
            )

    append_row(headers, is_header=True)
    for row in rows:
        append_row(row, is_header=False)
    return tbl


def make_plain_timeline_table(milestones: list[tuple[str, str, list[int]]]) -> ET.Element:
    """
    Build plain uncolored black-and-white Timeline table (Okt 2026 - Jan 2027, 16 weeks).
    Column widths: [432, 3340] + [260] * 16 = 7932 dxa. Zero <w:shd> cells.
    """
    col_widths = [432, 3340] + [260] * 16
    tbl = _init_bordered_table(col_widths)

    def add_cell(
        tr: ET.Element,
        width_dxa: int,
        text: str,
        *,
        bold: bool = False,
        jc: str = "center",
        grid_span: int = 1,
        v_merge: str | None = None,
        size_half_pt: int = 18,
    ) -> None:
        tc = ET.SubElement(tr, wtag("tc"))
        tcPr = ET.SubElement(tc, wtag("tcPr"))
        tcW = ET.SubElement(tcPr, wtag("tcW"))
        tcW.set(wtag("w"), str(width_dxa))
        tcW.set(wtag("type"), "dxa")
        if grid_span > 1:
            ET.SubElement(tcPr, wtag("gridSpan")).set(wtag("val"), str(grid_span))
        if v_merge is not None:
            vm = ET.SubElement(tcPr, wtag("vMerge"))
            if v_merge:
                vm.set(wtag("val"), v_merge)
        tcMar = ET.SubElement(tcPr, wtag("tcMar"))
        for mname, mval in (("top", "40"), ("bottom", "40"), ("left", "35"), ("right", "35")):
            m = ET.SubElement(tcMar, wtag(mname))
            m.set(wtag("w"), mval)
            m.set(wtag("type"), "dxa")
        ET.SubElement(tcPr, wtag("vAlign")).set(wtag("val"), "center")
        tc.append(
            make_p(
                text,
                jc=jc,
                size_half_pt=size_half_pt,
                bold=bold,
                color="000000",
                line=220,
                before=0,
                after=0,
                suppress_auto_hyphens=True,
            )
        )

    # Row 0: Title Banner
    tr0 = ET.SubElement(tbl, wtag("tr"))
    tr0_pr = ET.SubElement(tr0, wtag("trPr"))
    ET.SubElement(tr0_pr, wtag("tblHeader"))
    ET.SubElement(tr0_pr, wtag("cantSplit"))
    add_cell(tr0, sum(col_widths), "LINIMASA PELAKSANAAN PENELITIAN (OKTOBER 2026 – JANUARI 2027)", bold=True, grid_span=18)

    # Row 1: Years (No [vMerge restart], Nama Kegiatan [vMerge restart], 2026 [12 cols], 2027 [4 cols])
    tr1 = ET.SubElement(tbl, wtag("tr"))
    tr1_pr = ET.SubElement(tr1, wtag("trPr"))
    ET.SubElement(tr1_pr, wtag("tblHeader"))
    ET.SubElement(tr1_pr, wtag("cantSplit"))
    add_cell(tr1, 432, "No", bold=True, v_merge="restart")
    add_cell(tr1, 3340, "Nama Kegiatan", bold=True, v_merge="restart")
    add_cell(tr1, 260 * 12, "2026", bold=True, grid_span=12)
    add_cell(tr1, 260 * 4, "2027", bold=True, grid_span=4)

    # Row 2: Months (Okt, Nov, Des, Jan - each spans 4 weeks)
    tr2 = ET.SubElement(tbl, wtag("tr"))
    tr2_pr = ET.SubElement(tr2, wtag("trPr"))
    ET.SubElement(tr2_pr, wtag("tblHeader"))
    ET.SubElement(tr2_pr, wtag("cantSplit"))
    add_cell(tr2, 432, "", v_merge="")
    add_cell(tr2, 3340, "", v_merge="")
    for mlabel in ("Okt", "Nov", "Des", "Jan"):
        add_cell(tr2, 260 * 4, mlabel, bold=True, grid_span=4)

    # Row 3: Weeks 1..4 repeated 4 times
    tr3 = ET.SubElement(tbl, wtag("tr"))
    tr3_pr = ET.SubElement(tr3, wtag("trPr"))
    ET.SubElement(tr3_pr, wtag("tblHeader"))
    ET.SubElement(tr3_pr, wtag("cantSplit"))
    add_cell(tr3, 432, "", v_merge="")
    add_cell(tr3, 3340, "", v_merge="")
    for _ in range(4):
        for wk in ("1", "2", "3", "4"):
            add_cell(tr3, 260, wk, bold=True, size_half_pt=16)

    # Data rows
    for no, name, active_weeks in milestones:
        tr = ET.SubElement(tbl, wtag("tr"))
        ET.SubElement(tr, wtag("trPr")).append(ET.Element(wtag("cantSplit")))
        add_cell(tr, 432, no, jc="center", size_half_pt=18)
        add_cell(tr, 3340, name, jc="left", size_half_pt=18)
        active_set = set(active_weeks)
        for w_idx in range(1, 17):
            mark = "✓" if w_idx in active_set else ""
            add_cell(tr, 260, mark, bold=bool(mark), jc="center", size_half_pt=18)

    return tbl


def replace_p_content(
    p: ET.Element,
    markup_text: str,
    *,
    size_half_pt: int = 24,
    bold: bool = False,
    italic: bool = False,
    color: str = "000000",
    jc: str | None = None,
    line: int | None = None,
    after: int | None = None,
    preserve_page_break: bool = False,
    strip_tabs: bool = False,
) -> None:
    pPr = p.find(wtag("pPr"))
    if pPr is None:
        pPr = ET.Element(wtag("pPr"))
        p.insert(0, pPr)

    if strip_tabs:
        tabs = pPr.find(wtag("tabs"))
        if tabs is not None:
            pPr.remove(tabs)

    if jc is not None:
        jc_el = pPr.find(wtag("jc"))
        if jc_el is None:
            jc_el = ET.SubElement(pPr, wtag("jc"))
        jc_el.set(wtag("val"), jc)

    if line is not None or after is not None:
        sp = pPr.find(wtag("spacing"))
        if sp is None:
            sp = ET.SubElement(pPr, wtag("spacing"))
        if line is not None:
            sp.set(wtag("line"), str(line))
            sp.set(wtag("lineRule"), "auto")
        if after is not None:
            sp.set(wtag("after"), str(after))

    old_rPr = pPr.find(wtag("rPr"))
    if old_rPr is not None:
        pPr.remove(old_rPr)
    pPr.append(make_rPr(size_half_pt=size_half_pt, bold=bold, italic=italic, color=color))

    has_pb = preserve_page_break and any(
        br.get(wtag("type")) == "page" for br in p.findall(f".//{wtag('br')}")
    )

    keep_tags = {wtag("pPr"), wtag("bookmarkStart"), wtag("bookmarkEnd")}
    for child in list(p):
        if child.tag not in keep_tags:
            p.remove(child)

    add_inline_runs(
        p,
        markup_text,
        size_half_pt=size_half_pt,
        base_bold=bold,
        base_italic=italic,
        color=color,
    )

    if has_pb:
        r_pb = ET.SubElement(p, wtag("r"))
        r_pb.append(make_rPr(size_half_pt=size_half_pt, bold=bold, italic=italic, color=color))
        ET.SubElement(r_pb, wtag("br")).set(wtag("type"), "page")


def normalize_cell_black(cell: ET.Element) -> None:
    for c in cell.findall(f".//{wtag('color')}"):
        c.set(wtag("val"), "000000")
        for attr in list(c.attrib):
            if attr != wtag("val"):
                del c.attrib[attr]


def set_cell_text(
    cell: ET.Element,
    markup_text: str,
    *,
    jc: str | None = None,
    bold: bool | None = None,
    size_half_pt: int | None = None,
) -> None:
    p = cell.find(wtag("p"))
    if p is None:
        p = ET.SubElement(cell, wtag("p"))
    first_rPr = cell.find(f".//{wtag('rPr')}")
    size = size_half_pt or 24
    if size_half_pt is None and first_rPr is not None and first_rPr.find(wtag("sz")) is not None:
        size = int(first_rPr.find(wtag("sz")).get(wtag("val"), "24"))
    is_bold = bold if bold is not None else (first_rPr is not None and first_rPr.find(wtag("b")) is not None)
    replace_p_content(p, markup_text, size_half_pt=size, bold=is_bold, color="000000", jc=jc)
    normalize_cell_black(cell)


def strip_graphics_from_cell(tc: ET.Element) -> None:
    """Remove any embedded template ink/signature <w:drawing>, <w:pict>, or <mc:AlternateContent>."""
    graphic_tags = {wtag("drawing"), wtag("pict"), qname(MC_NS, "AlternateContent")}
    for p in tc.findall(wtag("p")):
        for child in list(p):
            if child.tag in graphic_tags:
                p.remove(child)
            elif child.tag == wtag("r"):
                for gc in list(child):
                    if gc.tag in graphic_tags:
                        child.remove(gc)


def rebuild_signature_header_cell(tc: ET.Element, role_label: str, *, blank_lines: int = 3, jc: str = "center") -> None:
    """Clean cell with single role label paragraph followed by clean empty signature space."""
    tcPr = tc.find(wtag("tcPr"))
    for child in list(tc):
        if child is not tcPr:
            tc.remove(child)
    tc.append(
        make_p(
            role_label,
            jc=jc,
            size_half_pt=24,
            bold=False,
            color="000000",
            line=240,
            before=0,
            after=0,
        )
    )
    for _ in range(blank_lines):
        tc.append(make_p("", jc=jc, size_half_pt=24, line=240, before=0, after=0))


def set_page_break_before_val(p: ET.Element, val: str = "0") -> None:
    pPr = p.find(wtag("pPr"))
    if pPr is None:
        pPr = ET.Element(wtag("pPr"))
        p.insert(0, pPr)
    pbb = pPr.find(wtag("pageBreakBefore"))
    if pbb is None:
        pbb = ET.SubElement(pPr, wtag("pageBreakBefore"))
    pbb.set(wtag("val"), val)


def compact_section_break_p(p: ET.Element) -> None:
    """
    Make a section-break anchor paragraph zero-content and schema-valid:
    strip stray tabs/runs, ensure <w:sectPr> is strictly the LAST child of <w:pPr>,
    and explicitly mark <w:type w:val="nextPage"/> inside <w:sectPr>.
    """
    pPr = p.find(wtag("pPr"))
    if pPr is None:
        return
    for child in list(p):
        if child is not pPr:
            p.remove(child)

    sect = pPr.find(wtag("sectPr"))
    if sect is None:
        return
    pPr.remove(sect)

    for tag in ("tabs", "spacing", "rPr"):
        old = pPr.find(wtag(tag))
        if old is not None:
            pPr.remove(old)

    sp = ET.SubElement(pPr, wtag("spacing"))
    sp.set(wtag("before"), "0")
    sp.set(wtag("after"), "0")
    sp.set(wtag("line"), "200")
    sp.set(wtag("lineRule"), "auto")

    rPr = ET.SubElement(pPr, wtag("rPr"))
    for sname in ("sz", "szCs"):
        el = ET.SubElement(rPr, wtag(sname))
        el.set(wtag("val"), "4")

    # Ensure <w:type w:val="nextPage"/> sits right after header/footer references inside <w:sectPr>
    type_el = sect.find(wtag("type"))
    if type_el is None:
        type_el = ET.Element(wtag("type"))
        insert_at = 0
        for idx, c in enumerate(list(sect)):
            if c.tag in (wtag("headerReference"), wtag("footerReference")):
                insert_at = idx + 1
        sect.insert(insert_at, type_el)
    type_el.set(wtag("val"), "nextPage")

    pPr.append(sect)


def strip_all_last_rendered_page_breaks(root: ET.Element) -> None:
    for parent in root.iter():
        for child in list(parent):
            if child.tag == wtag("lastRenderedPageBreak"):
                parent.remove(child)


def find_index_by_prefix(children: list[ET.Element], prefix: str, *, style: str | None = None) -> int:
    for i, el in enumerate(children):
        if el.tag != wtag("p"):
            continue
        if style is not None:
            ps = el.find(f"./{wtag('pPr')}/{wtag('pStyle')}")
            if ps is None or ps.get(wtag("val")) != style:
                continue
        txt = " ".join(el_text(el).split())
        if txt.startswith(prefix):
            return i
    raise RuntimeError(f"Could not find paragraph starting with {prefix!r} (style={style})")


# ==============================================================================
# VERIFIED 15 JOURNALS (2022-2026) — SYNCED AGAINST CROSSREF & OJS UMB
# ==============================================================================

ARTICLES_15: list[dict[str, str]] = [
    {
        "no": "1",
        "judul": "Comparative Analysis of ARIMA and Facebook Prophet Algorithms for E-Commerce Product Sales Forecasting",
        "topik": "Peramalan penjualan produk <i>e-commerce</i> menggunakan model deret waktu ARIMA dan Facebook Prophet.",
        "data": "Data historis transaksi <i>e-commerce</i> Amazon Sales Report dengan fokus pada kategori produk <i>Set</i>.",
        "metode": "Komparasi eksperimental algoritma statistik <i>Autoregressive Integrated Moving Average</i> (ARIMA) dan model aditif Facebook Prophet dengan evaluasi MAE dan RMSE.",
        "abstrak": "Penelitian ini membandingkan keandalan ARIMA dan Facebook Prophet dalam meramalkan tren penjualan produk <i>e-commerce</i> kategori <i>Set</i> pada Amazon Sales Report guna mendukung perencanaan stok dan strategi penjualan platform daring.",
        "hasil": "Facebook Prophet memperoleh MAE sebesar 35.412 dan RMSE sebesar 48.723, melampaui akurasi ARIMA dengan peningkatan efisiensi kesalahan prediksi sebesar 18,82%.",
        "kesimpulan": "Facebook Prophet lebih adaptif menangkap pola musiman <i>e-commerce</i> dibanding ARIMA, serta penelitian menyarankan eksplorasi model berbasis <i>boosting</i> seperti XGBoost untuk menangani fluktuasi nonlinear yang lebih kompleks.",
        "penulis": "Ersha Thoriq Ferdinansyah, Muhammad Roffi, Rafi Ramadhan, Elyandri Prasiwiningrum",
        "jurnal": "<i>Journal Collabits</i> (Universitas Mercu Buana), Vol. 3, No. 1, hlm. 87–95, 2026 (Ferdinansyah et al., 2026)",
        "ulasan": "Jurnal terbitan Fakultas Ilmu Komputer Universitas Mercu Buana ini memperkuat urgensi peramalan penjualan kategori produk <i>e-commerce</i> berbasis metrik MAE dan RMSE, serta secara eksplisit membuka ruang riset pemanfaatan XGBoost pada proyek ini.",
        "url": "https://publikasi.mercubuana.ac.id/index.php/collabits/article/view/37651",
    },
    {
        "no": "2",
        "judul": "Peramalan Penjualan Produk Menggunakan Extreme Gradient Boosting (XGBoost) dan Kerangka Kerja CRISP-DM untuk Pengoptimalan Manajemen Persediaan (Studi Kasus: UB Mart)",
        "topik": "Peramalan penjualan multi-produk ritel memakai XGBoost dalam kerangka kerja CRISP-DM untuk optimalisasi stok.",
        "data": "Data historis transaksi penjualan ritel UB Mart Kota Malang periode Januari 2020 hingga Juni 2023 pada 10 produk terlaris (<i>fast-moving products</i>).",
        "metode": "<i>Extreme Gradient Boosting</i> (XGBoost) terstruktur dalam tahapan CRISP-DM disertai transformasi logaritmik dan rekayasa fitur jumlah transaksi serta volume besar.",
        "abstrak": "Penelitian ini membangun model peramalan berbasis XGBoost dengan metodologi CRISP-DM pada 10 produk perputaran cepat di UB Mart Malang agar pengelola ritel mampu menyusun perencanaan persediaan secara terukur.",
        "hasil": "Model terbaik XGBoost yang dipadukan dengan rekayasa fitur temporal dan transformasi logaritmik mencatatkan performa kesalahan peramalan MAE sebesar 11,58 dan RMSE sebesar 29,19 unit.",
        "kesimpulan": "Kombinasi XGBoost dan alur CRISP-DM efektif memprediksi penjualan ritel 10 produk utama sehingga layak dijadikan dasar pengambilan keputusan pengadaan stok.",
        "penulis": "Raihan Winurputra, Dian Eka Ratnawati",
        "jurnal": "<i>Jurnal Teknologi Informasi dan Ilmu Komputer (JTIIK)</i>, Vol. 12, No. 2, hlm. 417–428, 2025 (Winurputra & Ratnawati, 2025)",
        "ulasan": "Artikel ini menjadi acuan langsung penerapan XGBoost pada 10 produk terlaris beserta transformasi logaritmik, yang kemudian diperluas pada proyek ini ke data transaksi <i>e-commerce</i> 24 bulan lengkap dengan audit PII dan modul Laravel.",
        "url": "https://doi.org/10.25126/jtiik.2025129451",
    },
    {
        "no": "3",
        "judul": "Optimization XGBoost Algorithm Using Parameter Tunning in Retail Sales Prediction",
        "topik": "Optimasi <i>hyperparameter</i> algoritma XGBoost dalam prediksi penjualan ritel.",
        "data": "Dataset transaksi penjualan ritel historis yang mencakup variabel temporal dan volume permintaan produk.",
        "metode": "Komparasi strategi optimasi <i>hyperparameter</i> XGBoost meliputi <i>Random Search</i>, <i>Grid Search</i>, dan <i>Bayesian Optimization</i> dengan evaluasi R<sup>2</sup>, MSE, RMSE, dan MAE.",
        "abstrak": "Penelitian ini mengkaji dampak penyetelan <i>hyperparameter</i> terhadap peningkatan akurasi regresi XGBoost dalam memprediksi penjualan ritel sekaligus menekan risiko <i>overfitting</i> dibandingkan konfigurasi bawaan.",
        "hasil": "Model XGBoost standar memperoleh R<sup>2</sup> sebesar 97,31% (0,9731), sedangkan optimasi terbaik menggunakan <i>Grid Search</i> meningkatkan koefisien determinasi R<sup>2</sup> menjadi 98,41% (0,9841) dengan penurunan <i>error</i> yang konsisten.",
        "kesimpulan": "Pengaturan <i>hyperparameter</i> seperti kedalaman pohon (<i>max_depth</i>), laju belajar (<i>learning_rate</i>), dan regularisasi terbukti vital memaksimalkan kinerja generalisasi XGBoost pada data ritel.",
        "penulis": "Hendra Wijaya, Dandy Pramana Hostiadi, Evi Triandini",
        "jurnal": "<i>Jurnal Nasional Pendidikan Teknik Informatika: JANAPATI</i>, Vol. 13, No. 3, hlm. 769–786, 2024 (Wijaya et al., 2024)",
        "ulasan": "Temuan ini menjadi landasan pemilihan pengendalian kedalaman pohon dangkal (<i>max_depth</i> = 3), <i>learning_rate</i> = 0,05, serta suku regularisasi L1 dan L2 agar model panel XGBoost tetap stabil.",
        "url": "https://doi.org/10.23887/janapati.v13i3.82214",
    },
    {
        "no": "4",
        "judul": "Sales Forecasting for Retail Business Using XGBoost Algorithm",
        "topik": "Peramalan penjualan ritel multi-kategori menggunakan algoritma XGBoost.",
        "data": "Data historis penjualan ritel multi-kategori periode 2019–2023 yang mencakup kategori <i>Beauty</i>, <i>Electronic</i>, dan <i>Imported Fashion</i> (satuan juta Baht).",
        "metode": "Pemodelan regresi XGBoost yang dibandingkan langsung dengan metode peramalan statistik konvensional (<i>original method</i>) menggunakan MAE dan RMSE per kategori.",
        "abstrak": "Artikel ini meneliti efektivitas algoritma XGBoost untuk memprediksi permintaan ritel pada beberapa lini kategori produk yang memiliki karakteristik tren dan musiman yang berbeda-beda.",
        "hasil": "XGBoost menurunkan rata-rata kesalahan MAE sebesar 29,23% dan RMSE sebesar 34,54% dibandingkan metode konvensional, misalnya pada kategori <i>Beauty</i> MAE turun dari 1,15 menjadi 0,49 dan RMSE dari 1,91 menjadi 0,61.",
        "kesimpulan": "Algoritma XGBoost mampu menangkap pola nonlinear lintas kategori barang ritel dengan tingkat kesalahan jauh lebih rendah daripada metode peramalan tradisional.",
        "penulis": "Prathana Dankorpho",
        "jurnal": "<i>Journal of Computer Science and Technology Studies</i>, Vol. 6, No. 2, hlm. 136–141, 2024 (Dankorpho, 2024)",
        "ulasan": "Studi ini menegaskan keunggulan XGBoost dalam menangani heterogenitas permintaan antarkategori barang, mendukung pendekatan model panel global 10 kategori pada penelitian ini.",
        "url": "https://doi.org/10.32996/jcsts.2024.6.2.15",
    },
    {
        "no": "5",
        "judul": "Developing and Preliminary Testing of a Machine Learning-Based Platform for Sales Forecasting Using a Gradient Boosting Approach",
        "topik": "Pengembangan platform web peramalan penjualan berbasis pendekatan <i>Gradient Boosting</i>.",
        "data": "Data historis penjualan ritel multi-produk yang diujicobakan melalui platform analitik terintegrasi.",
        "metode": "Perbandingan <i>Gradient Boosting Regressor</i> (GBR) dan XGBoost dengan penyetelan otomatis <i>GridSearchCV</i> (<i>n_estimators</i> = 500, <i>max_depth</i> = 4, <i>learning_rate</i> = 0,01) serta evaluasi MAPE, MSE, MAE, dan WAPE.",
        "abstrak": "Penelitian ini merancang sekaligus menguji purwarupa platform berbasis <i>machine learning</i> untuk peramalan penjualan ritel agar pengguna bisnis memperoleh proyeksi permintaan secara praktis.",
        "hasil": "Model regresi XGBoost secara konsisten mengungguli <i>Gradient Boosting</i> standar pada uji validasi dengan perbaikan kesalahan pada metrik WAPE berkisar antara 15% hingga 20%.",
        "kesimpulan": "Integrasi model XGBoost ke dalam platform perangkat lunak menjembatani hasil komputasi analitik dengan kebutuhan operasional perencanaan penjualan sehari-hari.",
        "penulis": "Antonio Panarese, Giuseppina Settanni, Valeria Vitti, Angelo Galiano",
        "jurnal": "<i>Applied Sciences</i>, Vol. 12, No. 21, Artikel 11054, 2022 (Panarese et al., 2022)",
        "ulasan": "Referensi ini memvalidasi keputusan arsitektural proyek untuk tidak berhenti pada eksperimen skrip, melainkan menyalurkan prediksi XGBoost ke antarmuka aplikasi web operasional berbasis Laravel.",
        "url": "https://doi.org/10.3390/app122111054",
    },
    {
        "no": "6",
        "judul": "Optimization of XGBoost Hyperparameters Using Three-Dimensional Learning AVOA for Retail Demand Prediction",
        "topik": "Prediksi permintaan ritel berbasis optimasi XGBoost menggunakan metode metaheuristik AVOA.",
        "data": "Sebanyak 990 rekaman data permintaan produk <i>Fast-Moving Consumer Goods</i> (FMCG) pada sektor ritel.",
        "metode": "Hibridisasi optimasi <i>Three-Dimensional Learning African Vultures Optimization Algorithm</i> (3DL-AVOA) pada XGBoost, dibandingkan dengan LSTM dan <i>Multi-Layer Perceptron</i> (MLP).",
        "abstrak": "Studi ini bertujuan meminimalkan kesalahan peramalan permintaan FMCG melalui penyetelan parameter XGBoost otomatis pada data deret waktu berjumlah menengah.",
        "hasil": "Model 3DL-AVOA-XGBoost mencapai nilai RMSE sebesar 22,53 ± 0,50 dan MAE sebesar 19,32 ± 0,33, terbukti mengungguli jaringan saraf tiruan LSTM dan MLP.",
        "kesimpulan": "Pada dataset permintaan ritel berukuran kurang dari seribu baris observasi, arsitektur berbasis pohon bertingkat seperti XGBoost bekerja lebih stabil daripada model <i>deep learning</i>.",
        "penulis": "Alza Noor Ibrahim, Dhea Qurrotun Nada, Rudi Nurdiansyah, Andoko",
        "jurnal": "<i>Jurnal Teknik Industri</i>, Vol. 28, No. 1, hlm. 1–12, 2026 (Ibrahim et al., 2026)",
        "ulasan": "Temuan pada skala 990 baris ini sangat relevan karena ukuran panel mingguan penelitian ini hampir identik (970 observasi panel), memperkuat alasan memilih XGBoost dibanding jaringan saraf dalam.",
        "url": "https://doi.org/10.9744/jti.28.1.1-12",
    },
    {
        "no": "7",
        "judul": "XGBoost-Based Demand Forecasting in Supply Chain Management Using Machine Learning Algorithm",
        "topik": "Peramalan permintaan rantai pasok menggunakan prapemrosesan, seleksi fitur, dan XGBoost.",
        "data": "Data permintaan rantai pasok historis yang diproses melalui normalisasi statistik Z-score.",
        "metode": "Kombinasi normalisasi Z-score, seleksi fitur <i>Genetic Algorithm</i> (GA), dan PSO-XGBoost yang dibandingkan dengan model SARIMA dan <i>Decision Tree</i>.",
        "abstrak": "Penelitian ini mengusulkan kerangka peramalan permintaan rantai pasok teroptimasi berbasis XGBoost untuk mengatasi kelemahan model statistik musiman terhadap fluktuasi permintaan.",
        "hasil": "Pendekatan berbasis XGBoost secara signifikan mengungguli SARIMA dan <i>Decision Tree</i> tunggal pada metrik akurasi peramalan rantai pasok.",
        "kesimpulan": "Kualitas prapemrosesan data dan pemilihan fitur yang tepat berperan penting membantu XGBoost menangkap sinyal permintaan dibandingkan pendekatan autoregresif klasik.",
        "penulis": "S. Nagadevi, G. Abirami, R. Vidhya, S. Selvakumar, C. Vijayalakshmi",
        "jurnal": "<i>International Journal of Interactive Mobile Technologies (iJIM)</i>, Vol. 19, No. 18, hlm. 161–174, 2025 (Nagadevi et al., 2025)",
        "ulasan": "Mendukung fokus Bab II dan III bahwa tahapan pembersihan data, seleksi fitur temporal, dan kontrol korelasi jauh lebih krusial daripada sekadar memakai model statistik klasik.",
        "url": "https://doi.org/10.3991/ijim.v19i18.57253",
    },
    {
        "no": "8",
        "judul": "Prediksi Penjualan Warung Kopi OI Menggunakan Metode Random Forest dan XGBoost",
        "topik": "Perbandingan algoritma <i>Random Forest</i> dan XGBoost untuk prediksi penjualan UMKM serta manajemen stok.",
        "data": "Dataset transaksi penjualan ritel minuman berskala UMKM selama 6 bulan dari repositori Kaggle.",
        "metode": "Komparasi eksperimental <i>Random Forest</i> dan XGBoost pada berbagai variasi rasio pembagian data latih dan uji (termasuk 80:20) dengan evaluasi akurasi, RMSE, dan MAPE.",
        "abstrak": "Artikel ini menguji penerapan model pembelajaran mesin <i>Random Forest</i> dan XGBoost untuk memprediksi permintaan produk guna mendukung perencanaan stok bahan baku UMKM.",
        "hasil": "Pembagian rasio data latih-uji 80:20 menghasilkan performa tertinggi dengan akurasi mencapai 72% pada kedua metode, dengan rata-rata akurasi stabilitas <i>Random Forest</i> 64% dan XGBoost 62%.",
        "kesimpulan": "Rasio <i>split</i> data 80:20 direkomendasikan sebagai proporsi optimal dalam evaluasi model peramalan penjualan skala usaha mikro untuk mencegah kekurangan maupun kelebihan stok.",
        "penulis": "Yulita Marilaeta Nurak, Syahroni Wahyu Iriananda, Fitri Marisa",
        "jurnal": "<i>JATI (Jurnal Mahasiswa Teknik Informatika)</i>, Vol. 9, No. 4, hlm. 5796–5802, 2025 (Nurak et al., 2025)",
        "ulasan": "Menunjukkan pentingnya proporsi 80:20 pada pemodelan penjualan, namun pada studi ini disempurnakan dengan pembagian kronologis (bukan acak) agar bebas kebocoran data masa depan.",
        "url": "https://doi.org/10.36040/jati.v9i4.13922",
    },
    {
        "no": "9",
        "judul": "Analisis Perbandingan XGBoost dan LightGBM dalam Prediksi Penjualan Ritel Walmart Store Sales",
        "topik": "Evaluasi komparatif XGBoost dan LightGBM menggunakan R<sup>2</sup>, MAE, dan RMSE pada data penjualan ritel.",
        "data": "Dataset publik <i>Walmart Store Sales</i> berjumlah 6.436 baris observasi yang mencakup penjualan mingguan dan variabel hari libur.",
        "metode": "Pemodelan paralel algoritma <i>gradient boosting</i> XGBoost dan LightGBM dengan evaluasi metrik regresi R<sup>2</sup>, MAE, dan RMSE.",
        "abstrak": "Penelitian ini membandingkan kinerja dua varian utama <i>gradient boosting</i>, yakni XGBoost dan LightGBM, dalam memprediksi variasi penjualan mingguan jaringan ritel.",
        "hasil": "XGBoost mencapai R<sup>2</sup> = 0,9596, MAE = 0,1194, dan RMSE = 0,2021, sedangkan LightGBM mencatatkan R<sup>2</sup> = 0,9663, MAE = 0,1120, dan RMSE = 0,1847.",
        "kesimpulan": "Baik XGBoost maupun LightGBM menghasilkan tingkat kecocokan prediksi sangat tinggi terhadap pola penjualan ritel yang dipengaruhi faktor musiman.",
        "penulis": "I Gusti Ayu Riyani Astarani, I Gede Surya Rahayuda",
        "jurnal": "<i>Jurnal Nasional Teknologi Informasi dan Aplikasinya (JNATIA)</i>, Vol. 3, No. 4, hlm. 717–728, 2025 (Astarani & Rahayuda, 2025)",
        "ulasan": "Menjadi acuan penggunaan kombinasi metrik evaluasi R<sup>2</sup>, MAE, dan RMSE secara bersama-sama, sekaligus memberi latar belakang rencana komparasi multi-algoritma saat lanjut ke Skripsi.",
        "url": "https://doi.org/10.24843/JNATIA.2025.v03.i04.p01",
    },
    {
        "no": "10",
        "judul": "Prediksi Penjualan Produk Menggunakan Algoritma Xtreme Gradient Boosting",
        "topik": "Implementasi XGBoost untuk peramalan penjualan toko ritel berskala kecil.",
        "data": "Data transaksi penjualan ritel lokal SRC Pak Didin mencakup 24 produk selama periode 3 bulan.",
        "metode": "Penerapan algoritma regresi XGBoost dan XGBoost Linear untuk memodelkan pola permintaan produk harian/periodik.",
        "abstrak": "Studi ini memanfaatkan algoritma Xtreme Gradient Boosting untuk membantu pemilik toko kelontong memproyeksikan jumlah penjualan produk di periode mendatang.",
        "hasil": "Pengujian memperoleh tingkat akurasi XGBoost Regression sebesar 96,56% serta varian XGBoost Linear dua variabel mencapai 99,59%.",
        "kesimpulan": "XGBoost terbukti akurat dan praktis diaplikasikan pada data transaksi ritel skala UMKM yang memiliki keterbatasan histori panjang.",
        "penulis": "Heni Sulastri, Zhehan Gustiyandi, Aradea",
        "jurnal": "<i>Jurnal Rekayasa Teknologi Informasi (JURTI)</i>, Vol. 9, No. 1, hlm. 20–29, 2025 (Sulastri et al., 2025)",
        "ulasan": "Menunjukkan relevansi XGBoost pada konteks ritel Indonesia, sementara proyek ini memperpanjang rentang observasi menjadi 24 bulan (105 minggu) agar pola musiman tahunan dan promo tanggal kembar terekam.",
        "url": "https://doi.org/10.30872/jurti.v9i1.20419",
    },
    {
        "no": "11",
        "judul": "Enhancing Supply Chain Management: A Comparative Study of Machine Learning Techniques with Cost–Accuracy and ESG-Based Evaluation for Forecasting and Risk Mitigation",
        "topik": "Perbandingan teknik <i>machine learning</i> dengan interpretabilitas SHAP untuk peramalan permintaan dan mitigasi risiko stok.",
        "data": "Dataset operasional rantai pasok dan logistik yang merekam variasi permintaan serta parameter risiko.",
        "metode": "Studi komparatif algoritma pembelajaran mesin berfokus pada XGBoost disertai analisis interpretabilitas fitur SHAP (<i>SHapley Additive exPlanations</i>).",
        "abstrak": "Penelitian ini mengevaluasi akurasi prediksi permintaan berbagai model pembelajaran mesin sekaligus mengaitkannya dengan efisiensi biaya, interpretabilitas faktor pemicu, dan mitigasi risiko rantai pasok.",
        "hasil": "Model XGBoost mencatatkan kesalahan rendah dengan MAE sebesar 0,1571 dan MAPE sebesar 0,48%, disertai transparansi atribusi fitur melalui SHAP.",
        "kesimpulan": "Keterjelasan kontribusi fitur (<i>feature importance</i>) menjadi elemen krusial agar hasil peramalan <i>machine learning</i> dapat dipercaya dalam keputusan manajemen risiko rantai pasok.",
        "penulis": "Mian Usman Sattar, Vishal Dattana, Raza Hasan, Salman Mahmood, Hamza Wazir Khan, Saqib Hussain",
        "jurnal": "<i>Sustainability</i>, Vol. 17, No. 13, Artikel 5772, 2025 (Sattar et al., 2025)",
        "ulasan": "Menguatkan rancangan proyek yang menampilkan bobot <i>feature importance</i> (seperti <i>Rolling Mean</i> 8 Minggu 30,7% dan <i>Lag</i> 1 Minggu 21,2%) secara transparan di <i>dashboard</i> pengguna.",
        "url": "https://doi.org/10.3390/su17135772",
    },
    {
        "no": "12",
        "judul": "Retail Sales Forecasting Using Tree-Based Machine Learning Models: An Empirical Study of Preprocessing Configurations and Feature Ablation",
        "topik": "Studi empiris konfigurasi prapemrosesan data dan ablasi fitur pada model berbasis pohon untuk peramalan penjualan ritel.",
        "data": "Dua dataset patokan ritel publik, yakni <i>BigMart Sales</i> (atribut produk/gerai tanpa promo) dan <i>Rossmann Store Sales</i> (mencakup fitur musiman dan promosi).",
        "metode": "Evaluasi sistematik lima konfigurasi prapemrosesan (C1 hingga C5) serta uji ablasi fitur pada model berbasis pohon (<i>GradientBoosting</i>, <i>RandomForest</i>, <i>ExtraTrees</i>) menggunakan metrik RMSE, MAE, dan R<sup>2</sup>.",
        "abstrak": "Artikel ini menginvestigasi sejauh mana konfigurasi prapemrosesan dan ketersediaan fitur musiman atau promosi menentukan kinerja akhir model peramalan penjualan berbasis pohon.",
        "hasil": "Pada <i>BigMart Sales</i> tanpa fitur musiman/promo, capaian tertinggi hanya R<sup>2</sup> = 0,611 (<i>GradientBoosting</i>); sebaliknya pada <i>Rossmann Store Sales</i> yang kaya fitur musiman dan promo, kinerja meningkat hingga R<sup>2</sup> = 0,884.",
        "kesimpulan": "Perancangan alur prapemrosesan data bersih serta kehadiran sinyal musiman dan promosi merupakan penentu utama akurasi peramalan penjualan berbasis pohon.",
        "penulis": "Sarah Albassam, Atheer Alqahtani, Amal Alazba",
        "jurnal": "<i>Applied Sciences</i>, Vol. 16, No. 15, Artikel 7556, 2026 (Albassam et al., 2026)",
        "ulasan": "Hasil R<sup>2</sup> = 0,611 tanpa variabel promosi eksternal memberi pembanding realistis bagi R<sup>2</sup> pengujian awal penelitian ini (0,6471) sekaligus membenarkan integrasi faktor pengali promo tanggal kembar (+13%).",
        "url": "https://doi.org/10.3390/app16157556",
    },
    {
        "no": "13",
        "judul": "A Machine Learning Framework: E-Commerce Retail Sales Forecasting with External Weather Features",
        "topik": "Kerangka peramalan penjualan ritel <i>e-commerce</i> menggunakan fitur riwayat <i>lag</i> dibandingkan variabel eksternal.",
        "data": "Dataset transaksi penjualan ritel <i>e-commerce</i> yang diperkaya dengan data kondisi cuaca eksternal.",
        "metode": "Perbandingan <i>Stacked LSTM</i>, <i>Random Forest</i>, XGBoost, dan CatBoost dengan evaluasi MAE, RMSE, sMAPE, dan R<sup>2</sup> serta analisis peran fitur <i>lag</i> historis.",
        "abstrak": "Studi ini mengukur kontribusi relatif antara sinyal deret waktu historis internal dengan faktor eksternal cuaca dalam meramalkan pendapatan penjualan ritel <i>e-commerce</i>.",
        "hasil": "Model terbaik mencapai MAE 28,50, RMSE 57,04, sMAPE 5,82%, dan R<sup>2</sup> 0,972; temuan pentingnya menunjukkan bahwa fitur <i>lag</i> penjualan historis menyumbang sinyal prediktif jauh lebih dominan dibandingkan faktor eksternal cuaca.",
        "kesimpulan": "Meskipun sinyal eksternal dapat melengkapi model, informasi historis deret waktu (terutama fitur <i>lag</i> jangka pendek) tetap menjadi penggerak utama akurasi peramalan ritel <i>e-commerce</i>.",
        "penulis": "Muhammad Zaka Shaheryar, Monzer Alharairi, Saman Hassanzadeh Amin, Saeed Zolfaghari",
        "jurnal": "<i>Logistics</i>, Vol. 10, No. 9, Artikel 214, 2026 (Shaheryar et al., 2026)",
        "ulasan": "Temuan dominasi fitur <i>lag</i> historis atas variabel eksternal memvalidasi keputusan penelitian ini memfokuskan 11 fitur internal berbasis riwayat <i>lag</i> dan <i>rolling</i> tanpa ketergantungan API eksternal.",
        "url": "https://doi.org/10.3390/logistics10090214",
    },
    {
        "no": "14",
        "judul": "A Predictive Analytics-Integrated Guaranteed Service Framework for Multi-Echelon Safety Stock Optimization",
        "topik": "Integrasi peramalan permintaan XGBoost dengan kerangka optimasi cadangan pengaman (<i>safety stock</i>).",
        "data": "Dataset <i>Walmart Recruiting–Store Sales Forecasting</i> dengan periode uji kronologis satu minggu ke depan selama 43 minggu per pengecer.",
        "metode": "Evaluasi kronologis XGBoost (fungsi objektif <i>reg:squarederror</i>, optimasi MAE) vs <i>Linear Regression</i>, Holt, dan <i>Seasonal Naïve</i> yang diumpankan ke <i>Guaranteed Service Model</i> (GSM) untuk target tingkat layanan siklus (CSL) 97%.",
        "abstrak": "Penelitian ini mengintegrasikan model prediksi permintaan berbasis XGBoost langsung ke dalam formulasi optimasi <i>safety stock</i> multi-eselon guna menekan biaya simpan tanpa mengorbankan ketersediaan stok.",
        "hasil": "XGBoost unggul menangkap fluktuasi nonlinear pada seri produk pilihan (RMSE, MAE, MAPE lebih rendah serta R<sup>2</sup> lebih tinggi) dan menurunkan total biaya simpan jaringan menjadi $123.141 dibandingkan <i>baseline</i> $131.150 pada tingkat layanan 97%.",
        "kesimpulan": "Menghubungkan keluaran peramalan XGBoost dengan perhitungan <i>safety stock</i> menghasilkan keputusan pengendalian persediaan yang lebih hemat biaya dan tangguh terhadap ketidakpastian permintaan.",
        "penulis": "Md. Abu Naim Shakil, Md. Nasif Hossain, Shamsul Arafat Chowdhury, Shahed Mahmud, Md. Mosharraf Hossain",
        "jurnal": "<i>PLOS ONE</i>, Vol. 21, No. 12, e0363894, 2026 (Shakil et al., 2026)",
        "ulasan": "Menjadi pijakan paling mutakhir bagi desain hilirisasi model penelitian ini yang langsung menerjemahkan proyeksi XGBoost 4 minggu menjadi angka target <i>restock</i> dengan opsi <i>safety stock</i> 5% hingga 40%.",
        "url": "https://doi.org/10.1371/journal.pone.0363894",
    },
    {
        "no": "15",
        "judul": "Sales Forecasting and Data-Driven Marketing Strategies for E-Commerce Platforms Using XGBoost",
        "topik": "Peramalan penjualan <i>e-commerce</i> berbasis data menggunakan XGBoost dengan penanganan nilai hilang dan pencilan.",
        "data": "Dataset tantangan peramalan penjualan platform <i>e-commerce</i> publik yang melalui tahap pembersihan nilai hilang serta penanganan pencilan.",
        "metode": "Prapemrosesan data transaksi <i>e-commerce</i>, pemodelan prediktif nonlinear XGBoost untuk peramalan penjualan, serta klasterisasi K-Means untuk strategi pemasaran terarah.",
        "abstrak": "Artikel ini membahas tantangan data penjualan <i>e-commerce</i> yang sarat pola nonlinear dan data hilang melalui kerangka kerja peramalan berbasis XGBoost serta segmentasi perilaku konsumen.",
        "hasil": "XGBoost efektif memodelkan hubungan nonlinear penjualan daring setelah pembersihan data hilang dan pencilan dilakukan dengan baik sebelum tahap pelatihan.",
        "kesimpulan": "<i>Pipeline</i> pembersihan data yang rapi berpadu dengan XGBoost memberikan dasar keputusan analitik yang kuat bagi pengelola platform <i>e-commerce</i>.",
        "penulis": "Minqiang Zhang, Linlin Wu",
        "jurnal": "<i>International Journal of Intelligent Information Technologies (IJIIT)</i>, Vol. 21, No. 1, hlm. 1–21, 2025 (Zhang & Wu, 2025)",
        "ulasan": "Mendukung rancangan penelitian ini yang memadukan alur prapemrosesan data bersih serta pemodelan XGBoost, dengan pendalaman khusus pada prediksi mingguan multi-kategori dan perencanaan persediaan.",
        "url": "https://doi.org/10.4018/IJIIT.382563",
    },
]


# ==============================================================================
# BAB I - BAB IV CONTENT BUILDERS
# ==============================================================================

def build_bab1_paragraphs() -> dict[str, list[ET.Element]]:
    return {
        "Latar Belakang": [
            make_body_p(
                "Pertumbuhan perdagangan elektronik (<i>e-commerce</i>) di Indonesia telah menggeser pola "
                "transaksi ritel menuju sistem digital yang mencatat setiap riwayat penjualan secara "
                "terperinci, mulai dari tanggal pemesanan, kategori produk, kuantitas unit, status pesanan, "
                "hingga waktu pengiriman. Meskipun jejak data transaksi tersedia berlimpah, sebagian besar "
                "pelaku usaha maupun manajer toko daring masih memanfaatkannya sebatas laporan rekapitulasi "
                "bulanan. Akibatnya, perencanaan pengadaan barang (<i>inventory planning</i>) kerap "
                "mengandalkan perkiraan intuitif yang rentan memicu kekurangan stok (<i>stockout</i>) saat "
                "permintaan melonjak maupun kelebihan persediaan (<i>overstock</i>) yang membebani biaya "
                "simpan ketika permintaan melemah (Ferdinansyah et al., 2026; Winurputra & Ratnawati, 2025)."
            ),
            make_body_p(
                "Permasalahan tersebut terkonfirmasi melalui eksplorasi dan audit awal pada dataset "
                "transaksi riil <i>marketplace</i> Indonesia selama 24 bulan (1 Desember 2023 hingga "
                "30 November 2025) yang menghimpun total 26.258 baris item transaksi mentah dan "
                "20.848 pesanan unik. Pesanan tersebut terdiri atas 17.768 pesanan selesai, 2.830 "
                "pesanan dibatalkan (13,57%), serta 250 pesanan aktif lainnya (1,20%) yang berada "
                "dalam tahap pengiriman atau masa garansi pengembalian. Setelah memisahkan seluruh "
                "pesanan batal, tercatat 22.733 baris item aktif dengan total volume penjualan "
                "44.783 unit pada 38 kategori produk, sedangkan nilai pendapatan bersih dari 17.768 "
                "pesanan selesai mencapai Rp1.045.550.734. Volume penjualan sangat terkonsentrasi pada "
                "kategori perlengkapan rumah tangga utama, khususnya Nampan / Tray (8.682 unit), "
                "Mangkok Sambal / Saus (7.811 unit), dan Celengan (7.644 unit), sementara puluhan "
                "kategori lain menunjukkan pola permintaan beragam yang menuntut pemodelan "
                "peramalan multi-kategori."
            ),
            make_body_p(
                "Di samping ketidakseimbangan antarkategori, audit kualitas data mentah (<i>raw data</i>) "
                "menemukan tiga tantangan teknis krusial yang umum diabaikan pada eksperimen dataset publik "
                "konvensional. Pertama, terdapat 1.980 pesanan unik (setara 2.434 baris item mentah: "
                "1.527 baris pada Desember 2024 dan 907 baris pada Juli 2025) yang mengalami kekosongan "
                "atribut cap waktu pemesanan (<i>Waktu Pesanan Dibuat</i>), sehingga berisiko menghilangkan "
                "hampir sepersepuluh riwayat transaksi apabila langsung dihapus. Kedua, berkas September 2024 "
                "memiliki 49 kolom atau kelebihan 32 kolom mentah tambahan dibandingkan 17 kolom standar "
                "bulan lainnya; kolom tambahan tersebut mengandung informasi pribadi (PII) seperti nama "
                "penerima, nomor telepon, <i>username</i> pembeli, alamat pengiriman, nomor resi, dan "
                "catatan pembeli yang wajib disanitasi agar pemodelan memenuhi prinsip keamanan privasi."
            ),
            make_body_p(
                "Tantangan ketiga berasal dari karakteristik distribusi penjualan yang sangat miring kanan "
                "(<i>right-skewed</i>) akibat adanya pembelian partai besar atau grosir hingga 256 unit "
                "dalam satu pesanan, disertai lonjakan periodik kampanye Promo Tanggal Kembar (1.1 hingga "
                "12.12). Pada hari promo tanggal kembar, rata-rata pesanan harian melonjak 2,21 kali lipat "
                "dari 23,7 pesanan menjadi 52,5 pesanan per hari, atau meningkat secara volume dari "
                "59,5 unit menjadi 113,04 unit per hari. Apabila data transaksi yang miring kanan ini "
                "langsung dimodelkan dengan pendekatan statistik linear biasa atau divalidasi secara acak "
                "(<i>random split</i>), hasil peramalan cenderung bias terhadap pencilan grosir serta rawan "
                "mengalami kebocoran informasi masa depan (<i>data leakage</i>) (Albassam et al., 2026; "
                "Shaheryar et al., 2026)."
            ),
            make_body_p(
                "Untuk menjawab tantangan tersebut, diperlukan alur rekayasa data terstruktur dari tahap data "
                "mentah hingga data panel mingguan bersih pada 10 kategori produk teratas sepanjang 105 minggu "
                "kalender (97 minggu efektif pascainisialisasi fitur <i>lag</i> 8 minggu, menghasilkan 970 "
                "observasi panel) yang dilatih menggunakan algoritma <i>Extreme Gradient Boosting</i> "
                "(XGBoost) (Chen & Guestrin, 2016) dengan transformasi target logaritmik (<i>log1p</i>) "
                "dan fitur deret waktu bebas kebocoran. Algoritma XGBoost dipilih sebagai fokus tunggal "
                "pada tahap proposal penelitian serta Pameran Hasil Karya Mahasiswa (PHKM) karena "
                "ketangguhannya memodelkan pola nonlinear dan efisiensi komputasinya pada data tabular "
                "skala menengah (Dankorpho, 2024; Ibrahim et al., 2026; Wijaya et al., 2024), sedangkan "
                "komparasi empiris lintas algoritma diposisikan sebagai pengembangan lanjutan pada tahap "
                "Skripsi atau Tugas Akhir. Selanjutnya, hasil proyeksi permintaan 4 minggu ke depan "
                "ditransformasikan menjadi kalkulator target pembelian ulang (<i>restock</i>) dengan "
                "cadangan pengaman (<i>safety stock</i> 5% hingga 40%) dan faktor penyesuaian promo "
                "tanggal kembar (+13%) ke dalam antarmuka <i>web dashboard</i> berbasis Laravel "
                "(Panarese et al., 2022; Shakil et al., 2026)."
            ),
        ],
        "Perumusan Masalah": [
            make_body_p(
                "Berdasarkan uraian latar belakang di atas, perumusan masalah dalam penelitian ini "
                "disusun menjadi empat pertanyaan penelitian sebagai berikut:",
                after=80,
            ),
            make_template_list_p(
                "Bagaimana merancang alur pengolahan data mentah (<i>raw data</i>) menjadi panel mingguan "
                "bersih yang memulihkan 1.980 pesanan tanpa cap waktu, menyaring 32 kolom bermuatan PII, "
                "memisahkan 2.830 pesanan batal, serta membentuk 11 fitur temporal bebas kebocoran data?",
                num_id=10,
                ilvl=0,
            ),
            make_template_list_p(
                "Bagaimana membangun dan melatih model prediksi penjualan mingguan multi-kategori "
                "menggunakan algoritma <i>Extreme Gradient Boosting</i> (XGBoost) dengan transformasi "
                "target logaritmik (<i>log1p</i>) guna meredam bias transaksi grosir ekstrem pada "
                "10 kategori produk teratas?",
                num_id=10,
                ilvl=0,
            ),
            make_template_list_p(
                "Bagaimana mengevaluasi kinerja generalisasi model XGBoost pada skema pembagian data "
                "kronologis 80:20 menggunakan metrik R<sup>2</sup>, <i>Mean Absolute Error</i> (MAE), dan "
                "<i>Root Mean Squared Error</i> (RMSE), serta mengidentifikasi fitur temporal yang paling "
                "dominan memengaruhi prediksi?",
                num_id=10,
                ilvl=0,
            ),
            make_template_list_p(
                "Bagaimana mengintegrasikan keluaran peramalan rekursif 4 minggu ke depan menjadi kalkulator "
                "rekomendasi <i>restock</i> yang memperhitungkan cadangan pengaman (<i>safety stock</i> 5% "
                "hingga 40%) serta faktor penyesuaian empiris promo tanggal kembar (+13%) pada "
                "<i>web dashboard</i> berbasis Laravel?",
                num_id=10,
                ilvl=0,
                after=120,
            ),
        ],
        "Tujuan Penelitian": [
            make_body_p(
                "Selaras dengan perumusan masalah yang telah ditetapkan, tujuan yang ingin dicapai pada "
                "penelitian ini adalah sebagai berikut:",
                after=80,
            ),
            make_template_list_p(
                "Merancang dan mengimplementasikan alur pembersihan serta prapemrosesan transaksi "
                "<i>e-commerce</i> 24 bulan dari data mentah menjadi dataset panel mingguan 10 kategori "
                "utama yang bebas informasi pribadi (PII), terpulihkan cap waktunya, dan bebas kebocoran "
                "data (<i>data leakage</i>).",
                num_id=11,
                ilvl=0,
            ),
            make_template_list_p(
                "Membangun dan melatih model regresi XGBoost dengan transformasi target <i>log1p</i> "
                "serta 11 fitur kalender dan deret waktu untuk memprediksi permintaan unit mingguan "
                "secara serentak pada 10 kategori produk <i>e-commerce</i> utama.",
                num_id=11,
                ilvl=0,
            ),
            make_template_list_p(
                "Mengevaluasi tingkat akurasi dan kestabilan model XGBoost pada pemisahan kronologis "
                "80:20 (780 observasi latih dan 190 observasi uji) menggunakan metrik R<sup>2</sup>, MAE, "
                "dan RMSE sekaligus memetakan bobot kepentingan fitur (<i>feature importance</i>).",
                num_id=11,
                ilvl=0,
            ),
            make_template_list_p(
                "Mengimplementasikan hasil peramalan 4 minggu ke depan bersama kalkulator target "
                "<i>restock</i> (opsi <i>safety stock</i> 5% hingga 40% serta simulasi promo tanggal kembar "
                "+13%) ke dalam prototipe analitik dan sistem <i>web dashboard</i> berbasis Laravel untuk "
                "mendukung keputusan pengelola toko daring.",
                num_id=11,
                ilvl=0,
                after=120,
            ),
        ],
        "Batasan Masalah": [
            make_body_p(
                "Agar ruang lingkup penelitian tetap terfokus dan terukur, ditetapkan lima batasan masalah "
                "sebagai berikut:",
                after=80,
            ),
            make_template_list_p(
                "<b>Cakupan dan Jumlah Total Dataset:</b> Data penelitian bersumber dari dataset publik "
                "Kaggle <i>Indonesia E-Commerce Sales & Shipping 2023–2025</i> (BakiTacos, 2025) rentang 24 "
                "bulan (1 Desember 2023 hingga 30 November 2025) dengan jumlah total <b>26.258 baris item "
                "transaksi mentah</b> yang merepresentasikan <b>20.848 pesanan unik</b> (17.768 pesanan "
                "selesai, 2.830 pesanan dibatalkan atau 13,57%, serta 250 pesanan aktif lainnya atau 1,20% "
                "dalam tahap pengiriman maupun masa garansi pengembalian), menghasilkan <b>22.733 baris item "
                "aktif</b> sebesar <b>44.783 unit</b> terjual pada <b>38 kategori produk</b> dengan nilai "
                "pendapatan pesanan selesai sebesar <b>Rp1.045.550.734</b>. Pemodelan panel mingguan "
                "difokuskan pada 10 kategori produk "
                "volume tertinggi selama <b>105 minggu kalender</b>, yang setelah inisialisasi <i>lag</i> "
                "8 minggu menghasilkan <b>97 minggu efektif</b> atau <b>970 observasi panel</b> (780 "
                "observasi data latih kronologis dan 190 observasi data uji kronologis).",
                num_id=25,
                ilvl=0,
            ),
            make_template_list_p(
                "<b>Fokus Algoritma Pemodelan:</b> Tahap Proposal Penelitian dan implementasi PHKM "
                "difokuskan pada pendalaman serta optimasi satu algoritma utama, yakni <i>Extreme Gradient "
                "Boosting</i> (XGBoost) berbasis regresi dengan transformasi target <i>log1p</i>, sementara "
                "<i>benchmarking</i> lintas algoritma dijadwalkan sebagai pengembangan tahap Skripsi/Tugas Akhir.",
                num_id=25,
                ilvl=0,
            ),
            make_template_list_p(
                "<b>Ruang Lingkup Fitur dan Persediaan:</b> Model menggunakan 11 fitur internal "
                "(<i>cat_id</i>, <i>month</i>, <i>week</i>, <i>lag_1</i>, <i>lag_2</i>, <i>lag_3</i>, "
                "<i>lag_4</i>, <i>lag_8</i>, <i>roll_4</i>, <i>roll_8</i>, dan <i>std_4</i>) dengan "
                "horizon proyeksi rekursif 4 minggu serta simulasi persediaan (<i>safety stock</i> 5% "
                "hingga 40% dan pengali promo tanggal kembar +13%), tanpa menyertakan variabel eksternal "
                "seperti stok fisik gudang riil, harga modal pemasok, maupun waktu tunggu pemasok.",
                num_id=25,
                ilvl=0,
            ),
            make_template_list_p(
                "<b>Sanitasi Privasi Data:</b> Seluruh 32 kolom mentah tambahan pada berkas September "
                "2024 yang memuat informasi pribadi (PII) konsumen maupun resi pengiriman dieliminasi pada "
                "tahap prapemrosesan sehingga sistem hanya mengolah lima atribut transaksi anonim.",
                num_id=25,
                ilvl=0,
            ),
            make_template_list_p(
                "<b>Lingkup Pengembangan Aplikasi:</b> Eksplorasi analitik dan validasi awal model "
                "dibangun menggunakan bahasa Python (Streamlit dan Plotly), sedangkan pengembangan "
                "<i>web dashboard</i> produksi untuk pameran karya PHKM menggunakan <i>framework</i> PHP "
                "Laravel secara terintegrasi.",
                num_id=25,
                ilvl=0,
                after=120,
            ),
        ],
        "Sistematika Penulisan": [
            make_body_p(
                "Sistematika penulisan Proposal Penelitian ini disusun mengikuti pedoman resmi Program "
                "Studi Teknik Informatika Universitas Mercu Buana sebagai berikut:",
                after=80,
            ),
            make_template_list_p("<b>BAB I PENDAHULUAN</b>", num_id=26, ilvl=0, after=20, keep_next=True),
            make_indented_desc_p(
                "Menguraikan latar belakang permasalahan perencanaan persediaan dan audit data mentah "
                "<i>e-commerce</i>, perumusan masalah empat poin, tujuan penelitian yang selaras satu lawan "
                "satu, batasan masalah beserta ukuran total dataset, serta sistematika penulisan."
            ),
            make_template_list_p("<b>BAB II TINJAUAN PUSTAKA</b>", num_id=26, ilvl=0, after=20, keep_next=True),
            make_indented_desc_p(
                "Membahas teori utama peramalan deret waktu panel, transformasi <i>log1p</i>, formulasi "
                "matematis XGBoost, metrik evaluasi (R<sup>2</sup>, MAE, RMSE), perencanaan persediaan "
                "(<i>safety stock</i> dan efek promo +13%), teori pendukung alur pengolahan data "
                "mentah hingga data siap latih, tinjauan 15 penelitian terdahulu (2022–2026) termasuk "
                "jurnal Universitas Mercu Buana, serta pemetaan celah penelitian (<i>research gap</i>)."
            ),
            make_template_list_p("<b>BAB III METODE PENELITIAN</b>", num_id=26, ilvl=0, after=20, keep_next=True),
            make_indented_desc_p(
                "Menjelaskan pendekatan penelitian kuantitatif eksperimental, desain sistem, subjek serta "
                "instrumen penelitian, spesifikasi perangkat keras dan lunak, tahapan alur kerja "
                "penelitian, teknik pengumpulan data, serta linimasa pelaksanaan penelitian."
            ),
            make_template_list_p("<b>BAB IV HASIL YANG DIHARAPKAN</b>", num_id=26, ilvl=0, after=20, keep_next=True),
            make_indented_desc_p(
                "Memaparkan pencapaian tujuan yang ditargetkan dari implementasi model prediksi XGBoost "
                "dan purwarupa <i>web dashboard</i> Laravel beserta kontribusinya terhadap bidang Teknologi "
                "Informasi dan pengelolaan toko daring."
            ),
            make_template_list_p("<b>DAFTAR PUSTAKA</b>", num_id=26, ilvl=0, after=20, keep_next=True),
            make_indented_desc_p(
                "Berisi seluruh sumber pustaka ilmiah resmi berbahasa Indonesia dan Inggris yang dirujuk "
                "dalam penulisan naskah proposal mengikuti format sitasi APA edisi ke-7."
            ),
            make_template_list_p("<b>LAMPIRAN</b>", num_id=26, ilvl=0, after=20, keep_next=True),
            make_indented_desc_p(
                "Memuat dokumen pendukung administratif pelaksanaan penelitian, termasuk kartu asistensi "
                "bimbingan proposal bersama dosen pembimbing.",
                after=120,
            ),
        ],
    }


def build_bab2_paragraphs(tabel_2_1: ET.Element, tabel_2_2: ET.Element) -> dict[str, list[ET.Element]]:
    return {
        "Teori Utama": [
            make_h3_bab2("Peramalan Deret Waktu (<i>Time Series Forecasting</i>) dan Data Panel"),
            make_body_p(
                "Peramalan deret waktu (<i>time series forecasting</i>) adalah teknik pemodelan kuantitatif "
                "untuk mengestimasi nilai masa depan suatu variabel berdasarkan pola pengamatan historis "
                "yang tersusun secara kronologis, seperti tren jangka panjang, siklus musiman, dan variasi "
                "acak (Hyndman & Athanasopoulos, 2021). Dalam lingkup bisnis <i>e-commerce</i> dengan "
                "banyak lini produk, pemodelan terpisah per kategori (<i>univariate forecasting</i>) kerap "
                "mengalami kekurangan sampel ketika sebuah kategori memiliki histori transaksi mingguan "
                "yang singkat. Pendekatan data panel global mengatasi keterbatasan ini dengan menyusun "
                "pengamatan mingguan berbagai kategori ke dalam satu struktur tabel terpadu sehingga model "
                "dapat mempelajari perilaku temporal lintas kategori secara bersamaan (Dankorpho, 2024; "
                "Shakil et al., 2026)."
            ),
            make_body_p(
                "Agar algoritma pembelajaran terawasi dapat memodelkan dinamika waktu, dibentuk fitur "
                "kelambanan (<i>lag features</i>) berupa penjualan minggu ke-1, 2, 3, 4, dan 8 sebelumnya "
                "(<i>lag_1</i>, <i>lag_2</i>, <i>lag_3</i>, <i>lag_4</i>, <i>lag_8</i>), serta statistik "
                "bergulir seperti rata-rata bergerak 4 dan 8 minggu (<i>roll_4</i>, <i>roll_8</i>) maupun "
                "simpangan baku 4 minggu (<i>std_4</i>). Seluruh statistik bergulir wajib digeser satu "
                "periode ke masa lalu menggunakan operasi <i>shift(1)</i> agar target minggu berjalan tidak "
                "bocor ke dalam fitur masukan (<i>data leakage</i>). Selain itu, pemisahan data latih dan "
                "data uji wajib dilakukan secara kronologis (misalnya rasio 80:20 berdasarkan tanggal batas "
                "waktu) sehingga model selalu dievaluasi pada rentang masa depan yang benar-benar belum "
                "pernah terlihat saat pelatihan (Shaheryar et al., 2026)."
            ),
            make_h3_bab2("Transformasi Logaritmik untuk Data Penjualan Miring Kanan"),
            make_body_p(
                "Data transaksi ritel daring umumnya memiliki sebaran miring ke kanan (<i>right-skewed</i>) "
                "karena sebagian besar pesanan berkuantitas kecil (1 hingga 3 unit), sementara sesekali "
                "muncul pembelian grosir ekstrem hingga ratusan unit per pesanan. Pada fungsi objektif "
                "kuadratik seperti <i>squared error</i>, pencilan bernilai sangat besar mendominasi "
                "gradien pelatihan sehingga prediksi pada minggu normal ikut terangkat secara tidak wajar "
                "(Winurputra & Ratnawati, 2025). Untuk menstabilkan variansi tanpa membuang transaksi sah "
                "bervolume tinggi sekaligus menjaga kompatibilitas terhadap minggu tanpa transaksi penjualan "
                "(bernilai nol), diterapkan transformasi target logaritmik <i>log1p</i> saat pelatihan serta "
                "transformasi balik <i>expm1</i> berbatas nonnegatif sebagaimana ditunjukkan pada Persamaan (2.1):"
            ),
            make_equation_table(
                "<i>y</i>'<sub><i>t</i></sub> = ln(1 + <i>y</i><sub><i>t</i></sub>)   "
                "dan   <i>ŷ</i><sub><i>t</i></sub> = max(0, exp(<i>ŷ</i>'<sub><i>t</i></sub>) − 1)",
                "(2.1)",
            ),
            make_body_p(
                "dengan <i>y</i><sub><i>t</i></sub> adalah jumlah unit penjualan aktual pada minggu "
                "ke-<i>t</i>, <i>y</i>'<sub><i>t</i></sub> adalah nilai target pada skala logaritmik, "
                "<i>ŷ</i>'<sub><i>t</i></sub> merupakan keluaran prediksi model pada skala "
                "logaritmik, dan <i>ŷ</i><sub><i>t</i></sub> menyatakan hasil prediksi unit "
                "penjualan pada skala asli dengan batas bawah bernilai nol.",
                first_line=0,
            ),
            make_h3_bab2("Algoritma <i>Extreme Gradient Boosting</i> (XGBoost)"),
            make_body_p(
                "<i>Extreme Gradient Boosting</i> (XGBoost) adalah pengembangan lanjutan dari algoritma "
                "<i>gradient boosted decision trees</i> (Friedman, 2001) yang dirancang oleh Chen dan "
                "Guestrin (2016) untuk membangun ansambel pohon regresi secara aditif dan berurutan. "
                "Setiap pohon baru dilatih untuk mengoreksi kesalahan residual prediksi pohon-pohon "
                "sebelumnya menggunakan ekspansi Taylor orde kedua pada fungsi kerugian. Secara umum, "
                "prediksi model ansambel XGBoost pada skala logaritmik dengan <i>K</i> buah pohon "
                "regresi dirumuskan pada Persamaan (2.2):"
            ),
            make_equation_table(
                "<i>ŷ</i>'<sub><i>i</i></sub> = ∑<sub><i>k</i>=1..<i>K</i></sub> "
                "<i>f</i><sub><i>k</i></sub>(<i>x</i><sub><i>i</i></sub>),   "
                "<i>f</i><sub><i>k</i></sub> ∈ <i>F</i>",
                "(2.2)",
            ),
            make_body_p(
                "dengan <i>ŷ</i>'<sub><i>i</i></sub> adalah nilai prediksi pada skala "
                "logaritmik untuk observasi panel ke-<i>i</i>, <i>x</i><sub><i>i</i></sub> adalah "
                "vektor 11 fitur masukan, <i>f</i><sub><i>k</i></sub> adalah fungsi pohon regresi "
                "ke-<i>k</i>, dan <i>F</i> merupakan ruang seluruh kemungkinan pohon regresi.",
                first_line=0,
            ),
            make_body_p(
                "Keunggulan utama XGBoost dibandingkan metode <i>boosting</i> klasik terletak pada penyertaan "
                "suku regularisasi eksplisit dalam fungsi objektifnya untuk mengendalikan kompleksitas pohon "
                "serta mencegah <i>overfitting</i> pada data berfluktuasi tinggi (Wijaya et al., 2024). "
                "Fungsi objektif pada iterasi <i>boosting</i> ke-<i>m</i> beserta komponen regularisasinya "
                "dinyatakan pada Persamaan (2.3):"
            ),
            make_equation_table(
                "<i>L</i><sup>(<i>m</i>)</sup> = ∑<sub><i>i</i>=1..<i>n</i></sub> "
                "<i>l</i>(<i>y</i>'<sub><i>i</i></sub>, <i>ŷ</i>'<sub><i>i</i></sub><sup>(<i>m</i>−1)</sup> "
                "+ <i>f</i><sub><i>m</i></sub>(<i>x</i><sub><i>i</i></sub>)) + Ω(<i>f</i><sub><i>m</i></sub>)\n"
                "dengan Ω(<i>f</i>) = γ<i>T</i> + (1/2)λ ∑<sub><i>j</i>=1..<i>T</i></sub> "
                "<i>w</i><sub><i>j</i></sub><sup>2</sup> + α ∑<sub><i>j</i>=1..<i>T</i></sub> "
                "|<i>w</i><sub><i>j</i></sub>|",
                "(2.3)",
            ),
            make_body_p(
                "dengan <i>L</i><sup>(<i>m</i>)</sup> adalah nilai fungsi objektif pada iterasi "
                "<i>boosting</i> ke-<i>m</i>, <i>l</i>(·) adalah fungsi kerugian kuadratik "
                "(<i>reg:squarederror</i>) terhadap target logaritmik <i>y</i>'<sub><i>i</i></sub>, "
                "<i>n</i> adalah jumlah observasi pelatihan, <i>T</i> adalah jumlah simpul daun pada pohon, "
                "<i>w</i><sub><i>j</i></sub> adalah bobot daun ke-<i>j</i>, sedangkan γ, λ, dan α "
                "berturut-turut menyatakan penalti pemecahan simpul, regularisasi L2, dan regularisasi L1. "
                "Pengendalian tambahan melalui <i>learning_rate</i>, kedalaman maksimum pohon "
                "(<i>max_depth</i>), dan pengambilan subsampel (<i>subsample</i> serta "
                "<i>colsample_bytree</i>) membantu menjaga ketahanan generalisasi model."
            ),
            make_h3_bab2("Metrik Evaluasi Model Regresi"),
            make_body_p(
                "Setelah prediksi skala logaritmik dikembalikan ke skala unit asli (<i>ŷ</i><sub><i>i</i></sub>) "
                "melalui Persamaan (2.1), evaluasi kinerja model prediksi penjualan pada data uji kronologis "
                "diukur menggunakan tiga metrik regresi yang saling melengkapi (Astarani & Rahayuda, 2025; "
                "Hyndman & Athanasopoulos, 2021; Pedregosa et al., 2011). Selain akurasi prediksi, "
                "transparansi kontribusi fitur (<i>feature importance</i>) turut diekstraksi agar keputusan "
                "pengadaan stok tetap dapat dijelaskan oleh pengelola bisnis (Sattar et al., 2025). Koefisien "
                "determinasi R<sup>2</sup> menggambarkan proporsi variansi data penjualan aktual yang "
                "berhasil dijelaskan oleh model, <i>Mean Absolute Error</i> (MAE) mengukur rata-rata selisih "
                "absolut dalam satuan unit asli agar mudah dipahami pengelola stok, sedangkan <i>Root Mean "
                "Squared Error</i> (RMSE) memberikan pembobotan kesalahan lebih besar ketika terjadi "
                "penyimpangan ekstrem saat lonjakan promo. Ketiga metrik dirumuskan berturut-turut pada "
                "Persamaan (2.4), (2.5), dan (2.6):"
            ),
            make_equation_table(
                "R<sup>2</sup> = 1 − [ ∑<sub><i>i</i>=1..<i>n</i></sub> "
                "(<i>y</i><sub><i>i</i></sub> − <i>ŷ</i><sub><i>i</i></sub>)<sup>2</sup> / "
                "∑<sub><i>i</i>=1..<i>n</i></sub> (<i>y</i><sub><i>i</i></sub> − <i>ȳ</i>)<sup>2</sup> ]",
                "(2.4)",
                after=60,
            ),
            make_body_p(
                "dengan <i>y</i><sub><i>i</i></sub> adalah nilai penjualan aktual ke-<i>i</i>, "
                "<i>ŷ</i><sub><i>i</i></sub> adalah nilai prediksi model pada skala unit asli, dan "
                "<i>ȳ</i> adalah rata-rata seluruh nilai penjualan aktual pada data uji.",
                first_line=0,
            ),
            make_equation_table(
                "MAE = (1/<i>n</i>) ∑<sub><i>i</i>=1..<i>n</i></sub> "
                "|<i>y</i><sub><i>i</i></sub> − <i>ŷ</i><sub><i>i</i></sub>|",
                "(2.5)",
                after=60,
            ),
            make_body_p(
                "dengan <i>n</i> adalah jumlah observasi uji dan |<i>y</i><sub><i>i</i></sub> − "
                "<i>ŷ</i><sub><i>i</i></sub>| merupakan besar kesalahan absolut prediksi pada "
                "setiap pengamatan mingguan dalam satuan unit produk.",
                first_line=0,
            ),
            make_equation_table(
                "RMSE = √[ (1/<i>n</i>) ∑<sub><i>i</i>=1..<i>n</i></sub> "
                "(<i>y</i><sub><i>i</i></sub> − <i>ŷ</i><sub><i>i</i></sub>)<sup>2</sup> ]",
                "(2.6)",
                after=60,
            ),
            make_body_p(
                "Akar kuadrat dari rata-rata galat kuadrat mengembalikan satuan RMSE ke satuan unit "
                "produk sekaligus membuatnya peka terhadap deviasi besar pada pekan kampanye promosi.",
                first_line=0,
            ),
            make_h3_bab2("Perencanaan Persediaan, <i>Safety Stock</i>, dan Efek Promo Tanggal Kembar"),
            make_body_p(
                "Prediksi permintaan baru bernilai operasional apabila diterjemahkan menjadi keputusan "
                "kuantitas pembelian stok (<i>restock</i>) dengan mempertimbangkan cadangan pengaman "
                "(<i>safety stock</i>) guna meredam ketidakpastian permintaan (Shakil et al., 2026). "
                "Dalam sistem usulan, prediksi permintaan dasar selama 4 minggu ke depan "
                "(<i>ŷ</i><sub><i>w</i></sub>) dikalikan faktor penyesuaian promosi "
                "(<i>m</i><sub>promo</sub>) serta ditambah persentase penyangga <i>safety stock</i> "
                "(<i>s</i> dalam rentang 5% hingga 40%) untuk memperoleh target pembelian stok bulat ke "
                "atas sesuai Persamaan (2.7):"
            ),
            make_equation_table(
                "Target <i>Restock</i> = ⌈ <i>m</i><sub>promo</sub> × ( ∑<sub><i>w</i>=1..4</sub> "
                "<i>ŷ</i><sub><i>w</i></sub> ) × (1 + <i>s</i> / 100) ⌉",
                "(2.7)",
                after=60,
            ),
            make_body_p(
                "dengan Target <i>Restock</i> menyatakan jumlah unit minimal yang perlu disiapkan selama "
                "horizon 4 minggu, <i>ŷ</i><sub><i>w</i></sub> adalah prediksi permintaan dasar pada "
                "minggu ke-<i>w</i> (<i>w</i> = 1, 2, 3, 4), <i>m</i><sub>promo</sub> adalah pengali "
                "simulasi kampanye promo tanggal kembar, dan <i>s</i> adalah persentase penyangga "
                "<i>safety stock</i> yang dipilih pengguna (5% sampai 40%).",
                first_line=0,
            ),
            make_body_p(
                "Nilai faktor penyesuaian promo tanggal kembar diturunkan secara empiris dari audit data "
                "transaksi 24 bulan yang menunjukkan peningkatan rata-rata volume penjualan harian dari "
                "59,5 unit pada hari normal menjadi 113,04 unit pada hari promo tanggal kembar (1.1 hingga "
                "12.12). Apabila dalam satu minggu kalender (7 hari) terdapat satu hari promo tanggal kembar, "
                "estimasi kenaikan total permintaan mingguan dirumuskan pada Persamaan (2.8):"
            ),
            make_equation_table(
                "Δ<sub>promo</sub> = (6 × 59,5 + 113,04) / (7 × 59,5) − 1 ≈ 0,1285 ≈ +13%",
                "(2.8)",
                after=60,
            ),
            make_body_p(
                "dengan Δ<sub>promo</sub> menyatakan proporsi kenaikan penjualan mingguan sebesar 12,85% "
                "atau dibulatkan menjadi +13%, sehingga sistem menerapkan nilai <i>m</i><sub>promo</sub> "
                "= 1,13 saat simulasi promo tanggal kembar diaktifkan pengguna pada <i>dashboard</i> "
                "dan <i>m</i><sub>promo</sub> = 1,00 untuk minggu operasional normal.",
                first_line=0,
            ),
        ],
        "Teori Pendukung": [
            make_h3_bab2("Karakteristik Data Transaksi <i>E-Commerce</i> dan Fenomena Promo Tanggal Kembar"),
            make_body_p(
                "Data transaksi platform <i>e-commerce</i> memiliki dinamika berbeda dari transaksi ritel "
                "konvensional luring. Setiap baris pada berkas ekspor <i>marketplace</i> umumnya berlevel "
                "item pesanan sehingga satu nomor pesanan dapat muncul dalam beberapa baris apabila pembeli "
                "memesan lebih dari satu variasi produk. Di samping itu, keberadaan status pembatalan "
                "pesanan menuntut pemisahan yang cermat agar perhitungan volume penjualan riil tidak "
                "tercampur dengan transaksi batal (Zhang & Wu, 2025). Pada ekosistem perdagangan daring "
                "di Indonesia, siklus promosi bulanan berpola tanggal dan bulan kembar seperti 1.1 hingga "
                "12.12 memicu lonjakan transaksi signifikan dibandingkan hari kerja biasa karena diskon, "
                "kupon gratis ongkos kirim, dan kampanye kilat <i>marketplace</i>."
            ),
            make_h3_bab2("Alur Pengolahan Data (<i>Raw Data</i> Menuju <i>Clean Data</i> dan Pelatihan Model)"),
            make_body_p(
                "Kualitas hasil prediksi sangat ditentukan oleh ketepatan transformasi data transaksi mentah "
                "(<i>raw data</i>) menjadi dataset siap latih (Albassam et al., 2026; Nagadevi et al., "
                "2025). Pada penelitian ini, rangkaian pengolahan data dirancang ke dalam lima tahap "
                "berurutan guna menjamin kebersihan data, kepatuhan privasi, serta bebas kebocoran waktu:",
                after=80,
            ),
            make_template_list_p(
                "<b>Tahap 1: Ingesti dan Audit Data Mentah (<i>Raw Data</i>).</b> Sebanyak 24 berkas "
                "transaksi bulanan berformat Excel (.xlsx) periode Desember 2023 hingga November 2025 "
                "beserta berkas rekap CSV gabungan (<i>all_months_clean.csv</i>) dihimpun (26.258 baris "
                "item mentah dan 20.848 pesanan unik). Audit awal memetakan anomali skema berupa "
                "kehadiran 49 kolom pada berkas September 2024 (kelebihan 32 kolom mentah dari standar "
                "17 kolom) serta kekosongan nilai pada kolom <i>Waktu Pesanan Dibuat</i> pada berkas "
                "Desember 2024 dan Juli 2025.",
                num_id=6,
                ilvl=0,
            ),
            make_template_list_p(
                "<b>Tahap 2: Pembersihan Data dan Sanitasi Privasi (<i>Clean Data</i>).</b> Dilakukan "
                "seleksi ketat terhadap lima atribut anonim non-PII (<i>order_id</i>, "
                "<i>product_category</i>, <i>Status Pesanan</i>, <i>Jumlah</i>, dan <i>order_dt</i>) "
                "sehingga 32 kolom tambahan pada berkas September 2024 yang memuat PII (nama penerima, "
                "nomor telepon, <i>username</i>, alamat rumah, nomor resi, dan catatan pembeli) tersaring "
                "sepenuhnya. Kekosongan tanggal pada 1.980 pesanan unik (2.434 baris item: 1.527 baris "
                "Desember 2024 dan 907 baris Juli 2025) dipulihkan memakai kolom cadangan <i>Waktu "
                "Pengiriman Diatur</i>. Setelah memisahkan 2.830 pesanan batal (13,57%), terbentuk data "
                "bersih sebanyak 22.733 baris item aktif berjumlah 44.783 unit pada 38 kategori produk.",
                num_id=6,
                ilvl=0,
            ),
            make_template_list_p(
                "<b>Tahap 3: Agregasi Panel Mingguan Multi-Kategori.</b> Dari 38 kategori produk, dipilih "
                "10 kategori dengan total penjualan unit tertinggi, lalu dilakukan penjumlahan kuantitas "
                "mingguan (<i>weekly resampling</i> berbasis akhir pekan Minggu) sepanjang 105 minggu "
                "kalender. Pekan tanpa transaksi untuk suatu kategori diisi nilai nol agar struktur panel "
                "deret waktu tetap kontinu.",
                num_id=6,
                ilvl=0,
            ),
            make_template_list_p(
                "<b>Tahap 4: Rekayasa Fitur Bebas Kebocoran dan Transformasi Target.</b> Pada setiap "
                "kategori dibentuk 11 fitur prediktor yang terdiri atas identitas kategori (<i>cat_id</i>), "
                "atribut kalender (<i>month</i>, <i>week</i>), lima fitur <i>lag</i> (<i>lag_1</i>, "
                "<i>lag_2</i>, <i>lag_3</i>, <i>lag_4</i>, <i>lag_8</i>), serta tiga statistik bergulir "
                "berbasis pergeseran <i>shift(1)</i> (<i>roll_4</i>, <i>roll_8</i>, <i>std_4</i>), "
                "sementara target unit ditransformasikan dengan <i>log1p</i>. Proses inisialisasi "
                "<i>lag</i> dan jendela 8 minggu menghasilkan 97 minggu efektif × 10 kategori atau "
                "970 observasi panel siap latih.",
                num_id=6,
                ilvl=0,
            ),
            make_template_list_p(
                "<b>Tahap 5: Pemisahan Kronologis dan Pelatihan Model.</b> Dataset panel diurutkan secara "
                "kronologis dan dibagi berdasarkan tanggal batas kuantil ke-80 menjadi 780 observasi data "
                "latih (78 minggu awal) dan 190 observasi data uji masa depan (19 minggu terakhir). "
                "Model <i>XGBRegressor</i> dilatih dengan <i>n_estimators</i> = 150, <i>max_depth</i> = 3, "
                "<i>learning_rate</i> = 0,05, <i>subsample</i> = 0,85, <i>colsample_bytree</i> = 0,85, "
                "<i>reg_alpha</i> = 0,5, dan <i>reg_lambda</i> = 1,5, lalu diekspor sebagai artefak "
                "<i>forecast_model.joblib</i> beserta ringkasan JSON (<i>dashboard_data.json</i>).",
                num_id=6,
                ilvl=0,
                after=120,
            ),
            make_h3_bab2("Arsitektur dan Teknologi Pengembangan Sistem"),
            make_body_p(
                "Agar pemodelan prediktif terpisah rapi dari antarmuka operasional pengguna, rancangan "
                "perangkat lunak memisahkan lapisan pemrosesan data dan pemodelan analitik dari lapisan "
                "aplikasi web sebagai berikut:",
                after=80,
            ),
            make_template_list_p(
                "<b>Lapisan Pemrosesan Data dan Pemodelan (Python 3.12):</b> Memanfaatkan Pandas, NumPy, "
                "dan OpenPyXL untuk alur pembersihan data 24 berkas transaksi; Scikit-Learn (Pedregosa "
                "et al., 2011) dan pustaka XGBoost untuk pelatihan serta evaluasi model; serta Joblib dan "
                "JSON untuk serialisasi model terlatih dan statistik proyeksi mingguan.",
                num_id=9,
                ilvl=0,
            ),
            make_template_list_p(
                "<b>Prototipe Analitik Awal (Streamlit dan Plotly):</b> Digunakan pada fase pengembangan "
                "awal untuk memverifikasi kinerja kurva prediksi aktual terhadap hasil model, "
                "memvisualisasikan bobot fitur, dan menguji logika kalkulator <i>restock</i> secara cepat.",
                num_id=9,
                ilvl=0,
            ),
            make_template_list_p(
                "<b>Lapisan Aplikasi Web Produksi PHKM (Laravel):</b> Menggunakan <i>framework</i> PHP "
                "Laravel dengan pola <i>Model-View-Controller</i> (MVC), Blade <i>templating</i>, basis "
                "data relasional MySQL atau SQLite, serta pustaka grafik interaktif Chart.js untuk "
                "menyajikan modul prediksi persediaan bersama fitur tim pada pameran hasil karya PHKM.",
                num_id=9,
                ilvl=0,
                after=120,
            ),
        ],
        "Penelitian Terdahulu": [
            make_body_p(
                "Sebagai landasan empiris sekaligus pembanding metodologi penelitian, dikaji lima belas "
                "artikel jurnal ilmiah terpublikasi dalam rentang lima tahun terakhir (2022–2026) yang "
                "relevan dengan peramalan penjualan ritel atau <i>e-commerce</i>, penerapan algoritma "
                "XGBoost, prapemrosesan data, serta integrasinya dengan perencanaan <i>safety stock</i>. "
                "Salah satu referensi utama merupakan publikasi dari Fakultas Ilmu Komputer Universitas "
                "Mercu Buana melalui <i>Journal Collabits</i> (Ferdinansyah et al., 2026). Rangkuman "
                "lengkap kelima belas penelitian terdahulu disajikan pada Tabel 2.1."
            ),
            make_seq_caption_p(
                "Tabel", 2, "1", "Penelitian Terdahulu",
                bookmark_id="201", bookmark_name="_Toc247917461", reset_to_one=True,
            ),
            tabel_2_1,
            make_body_p("", first_line=0, after=60),
        ],
        "Gap Penelitian": [
            make_body_p(
                "Berdasarkan hasil sintesis terhadap lima belas penelitian terdahulu pada Tabel 2.1, "
                "algoritma <i>Extreme Gradient Boosting</i> (XGBoost) telah terbukti konsisten unggul "
                "dalam memodelkan hubungan nonlinear pada data penjualan ritel maupun rantai pasok "
                "(Dankorpho, 2024; Ibrahim et al., 2026; Wijaya et al., 2024; Winurputra & Ratnawati, "
                "2025). Meskipun demikian, ditemukan lima celah penelitian (<i>research gap</i>) yang "
                "belum banyak ditangani secara terintegrasi dalam satu kerangka kerja khusus konteks "
                "<i>e-commerce</i> di Indonesia:"
            ),
            make_body_p(
                "Pertama, sebagian besar studi terdahulu mengandalkan dataset publik internasional yang "
                "sudah bersih atau berstruktur rapi seperti <i>Walmart</i>, <i>Rossmann</i>, dan "
                "<i>BigMart</i> (Albassam et al., 2026; Astarani & Rahayuda, 2025; Shakil et al., 2026), "
                "sehingga belum memaparkan protokol audit data mentah <i>marketplace</i> Indonesia seperti "
                "pemulihan cap waktu kosong pada ribuan pesanan serta eliminasi kolom PII tersembunyi. "
                "Kedua, penerapan XGBoost pada studi ritel lokal (Sulastri et al., 2025; Winurputra & "
                "Ratnawati, 2025) umumnya belum menggabungkan pemodelan panel global 10 kategori "
                "sekaligus dengan transformasi logaritmik <i>log1p</i> untuk meredam transaksi grosir "
                "ekstrem dalam rentang pengamatan 24 bulan."
            ),
            make_body_p(
                "Ketiga, beberapa studi evaluasi penjualan UMKM masih mengandalkan pembagian acak 80:20 "
                "(Nurak et al., 2025) yang berisiko memicu kebocoran waktu pada deret waktu. Keempat, "
                "belum ada studi peramalan <i>e-commerce</i> Indonesia yang menghubungkan hasil proyeksi "
                "mingguan 4 minggu dengan faktor penyesuaian empiris promo tanggal kembar (+13%) serta "
                "simulasi <i>safety stock</i> 5% hingga 40%. Kelima, mayoritas penelitian masih berhenti "
                "pada analisis model di skrip komputasi dan belum mendistribusikan artefak prediktif ke "
                "dalam sistem <i>web dashboard</i> modular berbasis Laravel seperti yang diusulkan dalam "
                "penelitian ini. Pemetaan lengkap celah penelitian dan posisi penelitian usulan dirangkum "
                "pada Tabel 2.2."
            ),
            make_seq_caption_p(
                "Tabel", 2, "2",
                "Pemetaan Celah Penelitian (<i>Research Gap</i>) dan Posisi Penelitian Usulan",
                bookmark_id="202", bookmark_name="_Toc247917499", reset_to_one=False,
            ),
            tabel_2_2,
        ],
    }


def build_tabel_2_2() -> ET.Element:
    headers = [
        "Aspek Penelitian",
        "Kondisi pada Penelitian Terdahulu (2022–2026)",
        "Kontribusi dan Posisi Penelitian Usulan",
    ]
    rows = [
        [
            "Kualitas Data Mentah & Privasi",
            "Mayoritas riset memakai dataset prabersih (<i>Walmart</i>, <i>Rossmann</i>, <i>BigMart</i>) atau tidak merinci pemulihan cap waktu kosong dan penyaringan PII (Albassam et al., 2026; Astarani & Rahayuda, 2025).",
            "Menerapkan audit data mentah 24 bulan (26.258 baris): pemulihan 1.980 pesanan unik tanpa cap waktu (2.434 baris item) serta eliminasi 32 kolom mentah tambahan bermuatan PII.",
        ],
        [
            "Arsitektur Pemodelan & Skala Data",
            "Didominasi model univariat per produk atau rentang histori pendek 3–6 bulan (Ferdinansyah et al., 2026; Nurak et al., 2025; Sulastri et al., 2025).",
            "Membangun satu model panel global XGBoost dengan transformasi target <i>log1p</i> pada Top-10 kategori selama 105 minggu kalender (97 minggu efektif, 970 observasi panel).",
        ],
        [
            "Disiplin Validasi Temporal",
            "Sebagian penelitian UMKM memakai pemisahan acak tanpa penegasan batas kronologis dan pergeseran fitur bergulir <i>shift(1)</i> (Nurak et al., 2025; Zhang & Wu, 2025).",
            "Menerapkan pemisahan kronologis murni 80:20 (780 observasi latih, 190 observasi uji) serta seluruh fitur <i>rolling</i> (<i>roll_4</i>, <i>roll_8</i>, <i>std_4</i>) dihitung di atas <i>shift(1)</i> agar bebas kebocoran waktu.",
        ],
        [
            "Hilirisasi Promo & <i>Safety Stock</i>",
            "Studi optimasi <i>safety stock</i> terfokus pada jaringan ritel AS tanpa memperhitungkan dinamika promo tanggal kembar Indonesia (Shakil et al., 2026).",
            "Menghubungkan proyeksi rekursif 4 minggu XGBoost langsung dengan faktor pengali empiris promo tanggal kembar (+13% / 1,13) serta penyangga <i>safety stock</i> fleksibel 5% sampai 40%.",
        ],
        [
            "Implementasi Aplikasi Web",
            "Umumnya berhenti pada evaluasi eksperimen <i>notebook</i> tanpa integrasi <i>dashboard</i> operasional ringan (Dankorpho, 2024; Ibrahim et al., 2026; Wijaya et al., 2024).",
            "Memaketkan model ringan (~180 KB) dan ringkasan JSON dari <i>pipeline</i> Python ke dalam prototipe Streamlit serta aplikasi <i>web dashboard</i> produksi berbasis Laravel.",
        ],
    ]
    return make_plain_grid_table(headers, rows, [1732, 3100, 3100])


def build_bab3_paragraphs() -> dict[str, list[ET.Element]]:
    tabel_3_1 = make_plain_grid_table(
        ["No", "Instrumen", "Kegunaan"],
        [
            [
                "1",
                "Dataset Transaksi <i>E-Commerce</i>",
                "Sumber data historis penjualan ritel daring periode 24 bulan (1 Desember 2023 hingga 30 November 2025) yang memuat 26.258 baris item mentah, 20.848 pesanan unik, dan 38 kategori produk.",
            ],
            [
                "2",
                "Modul Audit & Sanitasi Data",
                "Skrip prapemrosesan Python (Pandas & OpenPyXL) untuk memulihkan 1.980 pesanan tanpa tanggal melalui kolom cadangan serta menyaring 32 kolom mentah tambahan bermuatan PII.",
            ],
            [
                "3",
                "Pembangun Panel & Fitur Temporal",
                "Fungsi agregasi mingguan (<i>weekly resampling</i>) untuk menyusun panel Top-10 kategori sepanjang 105 minggu beserta 11 fitur bebas kebocoran (<i>shift(1)</i>) dan transformasi <i>log1p</i>.",
            ],
            [
                "4",
                "<i>Pipeline</i> Pelatihan XGBoost",
                "Lingkungan pemodelan Python (Scikit-Learn & XGBoost) untuk melatih <i>XGBRegressor</i> pada data latih kronologis 780 observasi dan menguji generalisasi pada 190 observasi masa depan.",
            ],
            [
                "5",
                "Evaluator Metrik & Interpretabilitas",
                "Modul perhitungan metrik R<sup>2</sup>, MAE, dan RMSE pada skala unit asli (<i>expm1</i>) serta ekstraksi skor kepentingan fitur (<i>feature importance</i>) untuk transparansi model.",
            ],
            [
                "6",
                "Prototipe <i>Dashboard</i> & Kalkulator <i>Restock</i>",
                "Antarmuka Streamlit/Plotly sebagai validasi awal serta arsitektur web produksi Laravel (MVC, Blade, Chart.js) untuk simulasi proyeksi 4 minggu, <i>safety stock</i> 5%–40%, dan promo +13%.",
            ],
            [
                "7",
                "Perangkat Uji & Reprodusibilitas",
                "Skrip verifikasi <i>random_state</i> = 42, pemeriksaan artefak <i>forecast_model.joblib</i> (~180 KB), dan validasi integritas struktur <i>dashboard_data.json</i>.",
            ],
        ],
        [600, 2300, 5032],
        center_cols={0},
    )

    tabel_3_2 = make_plain_grid_table(
        ["Komponen", "Spesifikasi"],
        [
            ["Perangkat Utama", "MacBook Air (Apple Silicon arm64)"],
            ["Sistem Operasi", "macOS 26.3 (Darwin arm64)"],
            ["Prosesor (CPU)", "Apple M2 (8-Core CPU)"],
            ["Kartu Grafis (GPU)", "Apple M2 Integrated GPU"],
            ["Memori (RAM)", "8 GB Unified Memory"],
            ["Penyimpanan (Storage)", "Internal Apple SSD"],
        ],
        [2400, 5532],
    )

    tabel_3_3 = make_plain_grid_table(
        ["Perangkat Lunak", "Versi", "Fungsi dalam Penelitian"],
        [
            ["Python", "3.12", "Bahasa pemrograman utama pengolahan data, rekayasa fitur, dan pelatihan model"],
            ["Pandas", ">= 2.1.0", "Manipulasi tabel transaksi Excel/CSV, sanitasi PII, dan agregasi panel mingguan"],
            ["NumPy", ">= 1.26.0", "Komputasi numerik vektor, transformasi <i>log1p</i>/<i>expm1</i>, dan perhitungan galat"],
            ["OpenPyXL", ">= 3.1.2", "Pembacaan dan audit berkas transaksi mentah berformat Excel (.xlsx)"],
            ["Scikit-Learn", ">= 1.4.0", "Evaluasi metrik R<sup>2</sup>, MAE, RMSE serta pemetaan parameter pemodelan"],
            ["XGBoost", ">= 2.0.0", "Implementasi algoritma regresi <i>Extreme Gradient Boosting</i> (<i>XGBRegressor</i>)"],
            ["Joblib", ">= 1.4.0", "Serialisasi model terlatih ke dalam artefak biner (<i>forecast_model.joblib</i>)"],
            ["Streamlit & Plotly", ">= 1.36.0 / >= 5.22.0", "Prototipe analitik awal serta visualisasi kurva proyeksi dan <i>feature importance</i>"],
            ["PHP & Laravel", "8.2+ / 11.x", "<i>Framework</i> aplikasi web MVC untuk <i>dashboard</i> produksi PHKM"],
            ["Chart.js & MySQL/SQLite", "Stabil", "Visualisasi grafik interaktif web dan penyimpanan ringkasan analitik aplikasi"],
            ["Visual Studio Code & Git", "Stabil", "Lingkungan pengembangan terpadu dan kontrol versi kode sumber proyek"],
        ],
        [2200, 1450, 4282],
        center_cols={1},
    )

    milestones = [
        ("1", "Bimbingan 1 (30 Okt, Judul Awal) & Eksplorasi Revisi Topik", [4, 5, 6, 7]),
        ("2", "Bimbingan 2 (27 Nov) & Penetapan Judul Final E-Commerce", [8]),
        ("3", "Pengumpulan, Audit Dataset 24 Bulan & Studi Literatur (15 Jurnal)", [8, 9, 10]),
        ("4", "Sanitasi PII, Rekayasa 11 Fitur, Pelatihan XGBoost & Prototipe", [8, 9]),
        ("5", "Penyusunan Bab I–II, Bimbingan 3 (9 Des) & Penyesuaian Format", [9, 10]),
        ("6", "Revisi Bab I–II, Penyusunan Bab III–IV & Bimbingan 4 (16 Des)", [10, 11]),
        ("7", "Pengembangan, Integrasi & Pengujian Web Dashboard Laravel", [11, 12, 13]),
        ("8", "Uji Kemiripan (Turnitin), Logbook & Pendaftaran Sempro", [11, 12]),
        ("9", "Persiapan & Pelaksanaan Pameran PHKM (7 Januari 2027)", [12, 13]),
        ("10", "Pelaksanaan Seminar Proposal (Tentatif), Revisi & Finalisasi", [13, 14, 15, 16]),
    ]
    tabel_3_4 = make_plain_timeline_table(milestones)

    return {
        "Pendekatan Penelitian": [
            make_body_p(
                "Penelitian ini menerapkan pendekatan kuantitatif eksperimental terapan di bidang Sains Data "
                "(<i>Data Science</i>) dan Rekayasa Perangkat Lunak. Pendekatan kuantitatif dipilih karena "
                "seluruh proses penarikan kesimpulan didasarkan pada pengukuran numerik objektif terhadap "
                "rekaman transaksi penjualan ritel daring selama 24 bulan, meliputi perhitungan agregat "
                "mingguan, transformasi matematis <i>log1p</i>, serta evaluasi galat regresi menggunakan "
                "metrik R<sup>2</sup>, <i>Mean Absolute Error</i> (MAE), dan <i>Root Mean Squared Error</i> "
                "(RMSE) pada data uji kronologis."
            ),
            make_body_p(
                "Sifat eksperimental terapan diwujudkan melalui perancangan alur pengolahan data terstruktur "
                "dari berkas mentah hingga data siap latih, pengujian kemampuan generalisasi algoritma "
                "tunggal <i>Extreme Gradient Boosting</i> (XGBoost) untuk peramalan 10 kategori produk "
                "secara serentak, serta hilirisasi hasil proyeksi ke dalam prototipe analitik dan aplikasi "
                "<i>web dashboard</i> operasional berbasis Laravel untuk perencanaan persediaan."
            ),
        ],
        "Desain Penelitian": [
            make_body_p(
                "Desain penelitian dirancang secara modular ke dalam enam blok pemrosesan yang memisahkan "
                "tahap ingesti dan sanitasi data, pembentukan fitur panel bebas kebocoran, pemodelan "
                "prediktif XGBoost, evaluasi kuantitatif, hingga integrasi antarmuka pengambilan keputusan. "
                "Untuk menjamin validitas internal eksperimen deret waktu, seluruh fitur statistik bergulir "
                "dihitung setelah pergeseran waktu <i>shift(1)</i> dan pemisahan data latih-uji "
                "diberlakukan ketat secara kronologis pada rasio 80:20 (kuantil waktu ke-80), tanpa "
                "pengacakan baris."
            ),
            make_body_p(
                "Reliabilitas dan reprodusibilitas penelitian dijaga melalui penetapan parameter acak "
                "deterministik (<i>random_state</i> = 42), penyimpanan bobot model terlatih dalam berkas "
                "<i>forecast_model.joblib</i> (~180 KB), serta ekspor skema data analitik ke berkas JSON "
                "terstruktur (<i>dashboard_data.json</i>). Rancangan lengkap arsitektur penelitian "
                "disajikan pada Gambar 3.1."
            ),
            make_inline_image_p("rId22", 301, "Desain Penelitian", IMG_3_1_PATH, width_cm=13.8),
            make_seq_caption_p(
                "Gambar", 3, "1", "Desain Penelitian",
                bookmark_id="301", bookmark_name="_Toc247917466", reset_to_one=True, keep_next=False,
            ),
        ],
        "Subjek Penelitian": [
            make_body_p(
                "Subjek penelitian ini adalah data historis transaksi perdagangan elektronik "
                "(<i>e-commerce</i>) pada <i>marketplace</i> Indonesia yang dihimpun dari dataset publik "
                "Kaggle <i>Indonesia E-Commerce Sales & Shipping 2023–2025</i> (BakiTacos, 2025) rentang waktu "
                "24 bulan sejak 1 Desember 2023 hingga 30 November 2025. Secara keseluruhan, populasi awal "
                "dataset terdiri atas 26.258 baris item transaksi mentah yang mencakup 20.848 pesanan unik "
                "(17.768 pesanan selesai, 2.830 pesanan dibatalkan atau sebesar 13,57%, serta 250 pesanan "
                "aktif lainnya atau 1,20% dalam tahap pengiriman maupun masa garansi pengembalian), "
                "dengan 22.733 baris item aktif berjumlah 44.783 unit produk pada 38 kategori serta nilai "
                "pendapatan pesanan selesai sebesar Rp1.045.550.734."
            ),
            make_body_p(
                "Dari 38 kategori yang tersedia, ditetapkan unit analisis pemodelan berupa 10 kategori "
                "produk dengan volume penjualan tertinggi (termasuk tiga kategori utama yaitu Nampan / Tray "
                "sebanyak 8.682 unit, Mangkok Sambal / Saus sebanyak 7.811 unit, dan Celengan sebanyak "
                "7.644 unit) yang diagregasi secara mingguan sepanjang 105 minggu kalender. Setelah "
                "inisialisasi fitur kelambanan (<i>lag_8</i>) dan rata-rata bergulir 8 minggu "
                "(<i>roll_8</i>), terbentuk sampel panel efektif sebanyak 97 minggu × 10 kategori atau "
                "970 observasi panel yang dibagi menjadi 780 observasi data latih (78 minggu awal sejak "
                "28 Januari 2024 hingga 20 Juli 2025) dan 190 observasi data uji masa depan (19 minggu "
                "terakhir sejak 27 Juli 2025 hingga 30 November 2025)."
            ),
        ],
        "Instrumen Penelitian": [
            make_body_p(
                "Instrumen penelitian mencakup keseluruhan perangkat lunak pemroses data, pustaka "
                "pemodelan prediktif, serta spesifikasi lingkungan komputasi yang digunakan untuk "
                "mengeksekusi eksperimen dan membangun aplikasi pendukung keputusan. Ringkasan fungsi "
                "masing-masing instrumen penelitian ditunjukkan pada Tabel 3.1."
            ),
            make_seq_caption_p(
                "Tabel", 3, "1", "Instrumen Penelitian",
                bookmark_id="311", bookmark_name="_Toc247917462", reset_to_one=True,
            ),
            tabel_3_1,
            make_body_p(
                "Adapun spesifikasi perangkat keras (<i>hardware</i>) serta perangkat lunak "
                "(<i>software</i>) yang digunakan selama pembersihan dataset, pelatihan model XGBoost, dan "
                "pengembangan sistem dirinci pada Tabel 3.2 dan Tabel 3.3.",
                first_line=0,
                before=120,
            ),
            make_seq_caption_p(
                "Tabel", 3, "2", "Spesifikasi Perangkat Keras (<i>Hardware</i>)",
                bookmark_id="312", bookmark_name="_Toc247917463", reset_to_one=False,
            ),
            tabel_3_2,
            make_body_p("", first_line=0, after=40),
            make_seq_caption_p(
                "Tabel", 3, "3", "Spesifikasi Perangkat Lunak (<i>Software</i>)",
                bookmark_id="313", bookmark_name="_Toc247917464", reset_to_one=False,
            ),
            tabel_3_3,
            make_body_p("", first_line=0, after=60),
        ],
        "Tahapan Penelitian": [
            make_body_p(
                "Pelaksanaan penelitian mengikuti tujuh tahapan sistematis mulai dari perumusan masalah "
                "dan penelaahan 15 literatur terkini hingga integrasi hasil prediksi ke aplikasi web serta "
                "penyiapan dokumen seminar proposal. Alur tahapan beserta mekanisme evaluasi ulang "
                "ditunjukkan pada Gambar 3.2."
            ),
            make_inline_image_p("rId23", 302, "Tahapan Penelitian", IMG_3_2_PATH, width_cm=13.8),
            make_seq_caption_p(
                "Gambar", 3, "2", "Tahapan Penelitian",
                bookmark_id="302", bookmark_name="_Toc247917467", reset_to_one=False, keep_next=False,
            ),
            make_template_list_p(
                "<b>Identifikasi Masalah dan Studi Literatur (15 Jurnal 2022–2026)</b>",
                num_id=27, ilvl=0, after=20, keep_next=True,
            ),
            make_indented_desc_p(
                "Merumuskan persoalan ketidakstabilan permintaan stok pada toko <i>e-commerce</i>, "
                "memastikan kesesuaian empat pertanyaan masalah dan empat tujuan penelitian, serta "
                "mengkaji 15 publikasi ilmiah terbaru termasuk jurnal terbitan Universitas Mercu Buana."
            ),
            make_template_list_p(
                "<b>Pengumpulan dan Audit Data Mentah (<i>Raw Data</i>)</b>",
                num_id=27, ilvl=0, after=20, keep_next=True,
            ),
            make_indented_desc_p(
                "Mengumpulkan 24 berkas transaksi bulanan Excel (.xlsx) dan 1 berkas rekap CSV "
                "(26.258 baris item mentah dan 20.848 pesanan unik) lalu mengaudit perbedaan jumlah "
                "kolom antarbulan dan kekosongan cap waktu pesanan."
            ),
            make_template_list_p(
                "<b>Pembersihan Data, Sanitasi PII, dan Agregasi Panel Mingguan</b>",
                num_id=27, ilvl=0, after=20, keep_next=True,
            ),
            make_indented_desc_p(
                "Membuang 32 kolom mentah tambahan yang mengandung PII pada berkas September 2024, "
                "memulihkan cap waktu 1.980 pesanan unik melalui kolom <i>Waktu Pengiriman Diatur</i>, "
                "menyisihkan 2.830 pesanan batal, serta mengagregasi Top-10 kategori menjadi panel 105 minggu."
            ),
            make_template_list_p(
                "<b>Rekayasa Fitur Bebas Kebocoran dan Transformasi Target</b>",
                num_id=27, ilvl=0, after=20, keep_next=True,
            ),
            make_indented_desc_p(
                "Membentuk 11 fitur (<i>cat_id</i>, <i>month</i>, <i>week</i>, lima fitur <i>lag</i>, "
                "serta tiga statistik bergulir <i>shift(1)</i>) bersama transformasi <i>log1p</i> hingga "
                "terbentuk 97 minggu efektif atau 970 observasi panel."
            ),
            make_template_list_p(
                "<b>Pelatihan dan Evaluasi Model XGBoost Kronologis 80:20</b>",
                num_id=27, ilvl=0, after=20, keep_next=True,
            ),
            make_indented_desc_p(
                "Melatih model <i>XGBRegressor</i> dengan regularisasi L1/L2 pada 780 observasi awal dan "
                "mengujinya pada 190 observasi masa depan menggunakan metrik R<sup>2</sup>, MAE, dan "
                "RMSE. Apabila performa belum memadai, dilakukan penyetelan parameter atau fitur ulang."
            ),
            make_template_list_p(
                "<b>Integrasi Proyeksi 4 Minggu, Kalkulator <i>Restock</i>, dan Web Laravel</b>",
                num_id=27, ilvl=0, after=20, keep_next=True,
            ),
            make_indented_desc_p(
                "Mengonversi proyeksi rekursif 4 minggu menjadi target pembelian ulang dengan opsi "
                "<i>safety stock</i> (5%–40%) dan pengali promo tanggal kembar (+13%), lalu menyajikannya "
                "di prototipe Streamlit dan merancang integrasinya ke antarmuka <i>dashboard</i> Laravel."
            ),
            make_template_list_p(
                "<b>Dokumentasi Proposal, Uji Kemiripan, dan Persiapan Sempro/PHKM</b>",
                num_id=27, ilvl=0, after=20, keep_next=True,
            ),
            make_indented_desc_p(
                "Menyusun naskah lengkap Proposal Penelitian sesuai <i>template</i> resmi Teknik Informatika "
                "UMB 2026, menjalankan uji kemiripan Turnitin Draft Coach™, serta memfinalisasi materi "
                "presentasi Seminar Proposal dan Pameran Hasil Karya Mahasiswa (PHKM).",
                after=120,
            ),
        ],
        "Teknik Pengumpulan Data": [
            make_body_p(
                "Pengumpulan data dalam penelitian ini menggunakan tiga teknik utama yang terverifikasi "
                "dan dapat ditelusuri kembali secara transparan:"
            ),
            make_body_p(
                "Pertama, pengumpulan data sekunder dilakukan dengan mengunduh dan menghimpun "
                "24 berkas catatan transaksi historis bulanan (.xlsx) beserta berkas rekap CSV dari "
                "repositori publik Kaggle <i>Indonesia E-Commerce Sales & Shipping 2023–2025</i> "
                "periode Desember 2023 hingga November 2025 (BakiTacos, 2025). Data "
                "sekunder ini dipilih karena merepresentasikan transaksi aktual harian pada platform "
                "<i>marketplace</i> di Indonesia, lengkap dengan status pembatalan, variasi kategori "
                "produk, dan lonjakan kampanye promo tanggal kembar bulanan."
            ),
            make_body_p(
                "Kedua, studi kepustakaan (<i>literature study</i>) dilakukan untuk mengumpulkan landasan "
                "teori dan komparasi metodologi melalui penelusuran repositori ilmiah terindeks (termasuk "
                "jurnal Universitas Mercu Buana <i>Journal Collabits</i>, JTIIK, JANAPATI, iJIM, "
                "<i>Applied Sciences</i>, dan <i>PLOS ONE</i>) dengan batasan publikasi lima tahun "
                "terakhir (2022–2026) serta pustaka acuan matematis utama."
            ),
            make_body_p(
                "Ketiga, pencatatan observasi eksperimen komputasional dilakukan secara otomatis melalui "
                "skrip pengujian Python yang mencatat jumlah baris prapembersihan maupun pascasanitasi, "
                "skor metrik evaluasi pada data uji kronologis, bobot kepentingan fitur, hingga ukuran "
                "serta struktur berkas keluaran model."
            ),
        ],
        "Timeline Penelitian": [
            make_body_p(
                "Pelaksanaan penelitian berlangsung selama empat bulan, yakni sejak akhir Oktober 2026 "
                "hingga Januari 2027. Kegiatan diawali dengan Bimbingan 1 pada 30 Oktober 2026 serta "
                "eksplorasi revisi topik hingga penetapan judul final pada Bimbingan 2 tanggal "
                "27 November 2026. Selanjutnya dilakukan pengumpulan dan audit dataset 24 bulan, studi "
                "literatur 15 jurnal, pemodelan awal XGBoost, serta penyusunan Bab I–II untuk dievaluasi "
                "pada Bimbingan 3 tanggal 9 Desember 2026. Pada pertengahan hingga akhir Desember 2026, "
                "fokus kegiatan diarahkan pada revisi Bab I–II, penyusunan Bab III–IV (Bimbingan 4 tanggal "
                "16 Desember 2026), pengembangan <i>web dashboard</i> Laravel, uji kemiripan Turnitin, serta "
                "pendaftaran Seminar Proposal. Pameran Hasil Karya Mahasiswa (PHKM) dijadwalkan pada "
                "7 Januari 2027, diikuti pelaksanaan sidang Seminar Proposal (tanggal tentatif menunggu "
                "jadwal resmi Program Studi), revisi pascasidang, dan finalisasi laporan Capstone Project "
                "pada Januari 2027. Rincian jadwal mingguan disajikan pada Tabel 3.4."
            ),
            make_seq_caption_p(
                "Tabel", 3, "4", "Timeline Penelitian",
                bookmark_id="314", bookmark_name="_Toc247917465", reset_to_one=False,
            ),
            tabel_3_4,
        ],
    }


def make_bab4_subitem(label: str, text_markup: str, *, num_id: int) -> ET.Element:
    """Create 'a. Tujuan: ...' style sub-item under BAB IV lists (ilvl=1) with clean indentation."""
    return make_template_list_p(
        f"<b>{label}:</b> {text_markup}",
        num_id=num_id,
        ilvl=1,
        left_indent=920,
        hanging=360,
        after=50,
    )


def build_bab4_paragraphs() -> dict[str, list[ET.Element]]:
    return {
        "Pencapaian Tujuan Penelitian": [
            make_body_p(
                "Hasil yang diharapkan dari pelaksanaan penelitian ini dirancang untuk menjawab secara "
                "langsung keempat tujuan penelitian yang telah ditetapkan pada Bab I sebagai berikut:",
                after=80,
            ),
            make_template_list_p(
                "<b>Terwujudnya Alur Data Mentah ke Panel Mingguan Bersih dan Bebas PII</b>",
                num_id=15, ilvl=0, after=40, keep_next=True,
            ),
            make_bab4_subitem(
                "Tujuan",
                "Mengolah 26.258 baris item transaksi mentah (20.848 pesanan unik, 24 bulan) menjadi "
                "dataset panel mingguan Top-10 kategori yang bersih, pulih cap waktunya, dan bebas PII.",
                num_id=15,
            ),
            make_bab4_subitem(
                "Pencapaian",
                "Menyaring 32 kolom mentah tambahan pada berkas September 2024 agar nol atribut PII "
                "terpapar ke model, memulihkan 1.980 pesanan unik (2.434 baris item) tanpa cap waktu, "
                "memisahkan 2.830 pesanan batal (13,57%), dan menyusun 970 observasi panel bersih.",
                num_id=15,
            ),
            make_bab4_subitem(
                "Hasil yang Diharapkan",
                "Dataset panel deret waktu mingguan terstruktur sepanjang 97 minggu efektif dengan "
                "11 fitur bebas <i>data leakage</i> (<i>shift(1)</i>) yang siap dilatih secara konsisten.",
                num_id=15,
            ),
            make_template_list_p(
                "<b>Tersedianya Model Regresi XGBoost Multi-Kategori Berbasis <i>log1p</i></b>",
                num_id=15, ilvl=0, after=40, keep_next=True,
            ),
            make_bab4_subitem(
                "Tujuan",
                "Membangun satu model prediksi global <i>XGBRegressor</i> untuk meramalkan permintaan "
                "unit mingguan secara simultan pada 10 kategori produk <i>e-commerce</i> terlaris.",
                num_id=15,
            ),
            make_bab4_subitem(
                "Pencapaian",
                "Menerapkan transformasi target <i>log1p</i>/<i>expm1</i> guna meredam bias transaksi "
                "grosir hingga 256 unit serta menerapkan regularisasi L1/L2 (<i>reg_alpha</i> = 0,5, "
                "<i>reg_lambda</i> = 1,5) pada pohon dangkal (<i>max_depth</i> = 3).",
                num_id=15,
            ),
            make_bab4_subitem(
                "Hasil yang Diharapkan",
                "Artefak model terlatih ringan (<i>forecast_model.joblib</i> sekitar 180 KB) yang "
                "mampu menghasilkan proyeksi permintaan nonnegatif untuk sepuluh kategori sekaligus.",
                num_id=15,
            ),
            make_template_list_p(
                "<b>Tervalidasinya Kinerja Kronologis dan Transparansi <i>Feature Importance</i></b>",
                num_id=15, ilvl=0, after=40, keep_next=True,
            ),
            make_bab4_subitem(
                "Tujuan",
                "Mengukur ketepatan generalisasi model XGBoost pada 190 observasi uji masa depan "
                "(20% kronologis terakhir) dan mengidentifikasi fitur temporal paling berpengaruh.",
                num_id=15,
            ),
            make_bab4_subitem(
                "Pencapaian",
                "Mengevaluasi metrik R<sup>2</sup>, MAE, dan RMSE secara objektif serta mengekstrak "
                "peringkat bobot kepentingan fitur, yang pada uji awal menunjukkan R<sup>2</sup> = 0,6471, "
                "MAE = 19,25 unit/minggu, RMSE = 30,71 unit/minggu, serta dominasi fitur "
                "<i>Rolling Mean</i> 8 Minggu (30,7%) dan <i>Lag</i> 1 Minggu (21,2%).",
                num_id=15,
            ),
            make_bab4_subitem(
                "Hasil yang Diharapkan",
                "Bukti empiris akurasi model yang memadai dan dapat dijelaskan kepada pengguna bisnis "
                "sebagai dasar kepercayaan dalam perencanaan stok (Sattar et al., 2025).",
                num_id=15,
            ),
            make_template_list_p(
                "<b>Terintegrasinya Proyeksi 4 Minggu dan Kalkulator <i>Restock</i> pada Web Laravel</b>",
                num_id=15, ilvl=0, after=40, keep_next=True,
            ),
            make_bab4_subitem(
                "Tujuan",
                "Menerjemahkan proyeksi rekursif 4 minggu menjadi rekomendasi target pengadaan barang "
                "melalui aplikasi web yang mudah dioperasikan pada pameran karya PHKM.",
                num_id=15,
            ),
            make_bab4_subitem(
                "Pencapaian",
                "Menghubungkan keluaran model (<i>dashboard_data.json</i>) dengan simulasi "
                "<i>safety stock</i> 5% hingga 40% dan pengali empiris promo tanggal kembar (+13% atau "
                "1,13) dari prototipe Streamlit ke antarmuka web MVC Laravel bersama Chart.js.",
                num_id=15,
            ),
            make_bab4_subitem(
                "Hasil yang Diharapkan",
                "Sistem pendukung keputusan persediaan operasional yang membantu toko <i>e-commerce</i> "
                "meminimalkan risiko <i>stockout</i> saat promo maupun <i>overstock</i> pada pekan reguler.",
                num_id=15,
            ),
        ],
        "Kontribusi Terhadap Bidang Teknologi Informasi": [
            make_body_p(
                "Kontribusi penelitian ini terhadap pengembangan ilmu komputer dan praktik rekayasa "
                "perangkat lunak di bidang Teknologi Informasi diuraikan menjadi lima poin berikut:",
                after=80,
            ),
            make_template_list_p(
                "<b>Protokol Sanitasi Privasi dan Audit Data Mentah <i>E-Commerce</i> Indonesia</b>",
                num_id=16, ilvl=0, after=40, keep_next=True,
            ),
            make_bab4_subitem(
                "Kontribusi",
                "Memberikan acuan konkret penanganan ketidakkonsistenan skema ekspor <i>marketplace</i> "
                "(32 kolom tambahan bermuatan PII pada September 2024) dan pemulihan ribuan cap waktu "
                "pesanan kosong tanpa membuang histori transaksi berharga.",
                num_id=16,
            ),
            make_bab4_subitem(
                "Dampak",
                "Menjamin pemodelan analitik ritel daring berjalan aman terhadap privasi konsumen "
                "sekaligus menjaga kelengkapan seri waktu historis.",
                num_id=16,
            ),
            make_template_list_p(
                "<b>Disiplin Validasi Temporal Bebas <i>Data Leakage</i> pada Data Penjualan Miring Kanan</b>",
                num_id=16, ilvl=0, after=40, keep_next=True,
            ),
            make_bab4_subitem(
                "Kontribusi",
                "Mendemonstrasikan kombinasi transformasi target <i>log1p</i>, pergeseran fitur "
                "bergulir <i>shift(1)</i>, dan pemisahan kronologis murni 80:20 pada panel Top-10 "
                "kategori dengan transaksi grosir ekstrem hingga 256 unit.",
                num_id=16,
            ),
            make_bab4_subitem(
                "Dampak",
                "Menjadi referensi metodologis bagi penelitian mahasiswa maupun praktisi agar evaluasi "
                "deret waktu ritel terbebas dari bias optimisme akibat pembagian data acak.",
                num_id=16,
            ),
            make_template_list_p(
                "<b>Hilirisasi Peramalan ML dengan Faktor Promo Tanggal Kembar Lokal</b>",
                num_id=16, ilvl=0, after=40, keep_next=True,
            ),
            make_bab4_subitem(
                "Kontribusi",
                "Merumuskan penghitungan empiris faktor pengali promo tanggal kembar (+13%) yang "
                "langsung digabungkan ke kalkulator <i>restock</i> berbasis <i>safety stock</i> 5%–40%.",
                num_id=16,
            ),
            make_bab4_subitem(
                "Dampak",
                "Menjembatani keluaran matematis algoritma <i>machine learning</i> menjadi angka unit "
                "pengadaan stok yang relevan dengan kalender promosi pasar <i>e-commerce</i> Indonesia.",
                num_id=16,
            ),
            make_template_list_p(
                "<b>Arsitektur Modular Integrasi <i>Pipeline</i> Python dan Aplikasi Web Laravel</b>",
                num_id=16, ilvl=0, after=40, keep_next=True,
            ),
            make_bab4_subitem(
                "Kontribusi",
                "Merancang pemisahan bersih antara lapisan komputasi pelatihan Python dengan antarmuka "
                "produksi PHP Laravel menggunakan artefak JSON dan model ringan (~180 KB).",
                num_id=16,
            ),
            make_bab4_subitem(
                "Dampak",
                "Memudahkan kolaborasi modul tim pada Pameran Hasil Karya Mahasiswa (PHKM) serta "
                "memastikan pemeliharaan aplikasi web tetap efisien tanpa ketergantungan komputasi berat.",
                num_id=16,
            ),
            make_template_list_p(
                "<b>Fondasi <i>Baseline</i> untuk Penelitian Lanjutan Multi-Algoritma (Skripsi/TA)</b>",
                num_id=16, ilvl=0, after=40, keep_next=True,
            ),
            make_bab4_subitem(
                "Kontribusi",
                "Menyediakan <i>benchmark</i> terukur satu model utama XGBoost lengkap dengan protokol "
                "data bersih dan metrik kronologis yang siap dibandingkan lebih lanjut di tahap Skripsi.",
                num_id=16,
            ),
            make_bab4_subitem(
                "Dampak",
                "Mempercepat kelanjutan riset mahasiswa Teknik Informatika Universitas Mercu Buana ke "
                "arah komparasi lintas algoritma (seperti LightGBM, CatBoost, atau metode hibrida).",
                num_id=16,
            ),
        ],
    }


# ==============================================================================
# DAFTAR PUSTAKA (20 VERIFIED REFERENCES, APA 7TH, ALPHABETICAL, CLICKABLE LINKS)
# ==============================================================================

BIBLIOGRAPHY_APA7: list[str] = [
    (
        "Albassam, S., Alqahtani, A., & Alazba, A. (2026). Retail sales forecasting using "
        "tree-based machine learning models: An empirical study of preprocessing configurations and "
        "feature ablation. <i>Applied Sciences</i>, <i>16</i>(15), 7556. "
        '<a href="https://doi.org/10.3390/app16157556">https://doi.org/10.3390/app16157556</a>'
    ),
    (
        "Astarani, I. G. A. R., & Rahayuda, I. G. S. (2025). Analisis perbandingan XGBoost dan "
        "LightGBM dalam prediksi penjualan ritel Walmart Store Sales. <i>Jurnal Nasional Teknologi "
        "Informasi dan Aplikasinya (JNATIA)</i>, <i>3</i>(4), 717–728. "
        '<a href="https://doi.org/10.24843/JNATIA.2025.v03.i04.p01">https://doi.org/10.24843/JNATIA.2025.v03.i04.p01</a>'
    ),
    (
        "BakiTacos. (2025). <i>Indonesia e-commerce sales & shipping 2023–2025</i> (Version 6) "
        "[Data set]. Kaggle. "
        '<a href="https://www.kaggle.com/datasets/bakitacos/indonesia-e-commerce-sales-and-shipping-20232025">'
        "https://www.kaggle.com/datasets/bakitacos/indonesia-e-commerce-sales-and-shipping-20232025</a>"
    ),
    (
        "Chen, T., & Guestrin, C. (2016). XGBoost: A scalable tree boosting system. In "
        "<i>Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and "
        "Data Mining</i> (pp. 785–794). Association for Computing Machinery. "
        '<a href="https://doi.org/10.1145/2939672.2939785">https://doi.org/10.1145/2939672.2939785</a>'
    ),
    (
        "Dankorpho, P. (2024). Sales forecasting for retail business using XGBoost algorithm. "
        "<i>Journal of Computer Science and Technology Studies</i>, <i>6</i>(2), 136–141. "
        '<a href="https://doi.org/10.32996/jcsts.2024.6.2.15">https://doi.org/10.32996/jcsts.2024.6.2.15</a>'
    ),
    (
        "Ferdinansyah, E. T., Roffi, M., Ramadhan, R., & Prasiwiningrum, E. (2026). Comparative "
        "analysis of ARIMA and Facebook Prophet algorithms for e-commerce product sales "
        "forecasting. <i>Journal Collabits</i>, <i>3</i>(1), 87–95. "
        '<a href="https://publikasi.mercubuana.ac.id/index.php/collabits/article/view/37651">'
        "https://publikasi.mercubuana.ac.id/index.php/collabits/article/view/37651</a>"
    ),
    (
        "Friedman, J. H. (2001). Greedy function approximation: A gradient boosting machine. "
        "<i>The Annals of Statistics</i>, <i>29</i>(5), 1189–1232. "
        '<a href="https://doi.org/10.1214/aos/1013203451">https://doi.org/10.1214/aos/1013203451</a>'
    ),
    (
        "Hyndman, R. J., & Athanasopoulos, G. (2021). <i>Forecasting: Principles and practice</i> "
        '(3rd ed.). OTexts. <a href="https://otexts.com/fpp3/">https://otexts.com/fpp3/</a>'
    ),
    (
        "Ibrahim, A. N., Nada, D. Q., Nurdiansyah, R., & Andoko. (2026). Optimization of XGBoost "
        "hyperparameters using three-dimensional learning AVOA for retail demand prediction. "
        "<i>Jurnal Teknik Industri</i>, <i>28</i>(1), 1–12. "
        '<a href="https://doi.org/10.9744/jti.28.1.1-12">https://doi.org/10.9744/jti.28.1.1-12</a>'
    ),
    (
        "Nagadevi, S., Abirami, G., Vidhya, R., Selvakumar, S., & Vijayalakshmi, C. (2025). "
        "XGBoost-based demand forecasting in supply chain management using machine learning "
        "algorithm. <i>International Journal of Interactive Mobile Technologies (iJIM)</i>, "
        '<i>19</i>(18), 161–174. <a href="https://doi.org/10.3991/ijim.v19i18.57253">https://doi.org/10.3991/ijim.v19i18.57253</a>'
    ),
    (
        "Nurak, Y. M., Iriananda, S. W., & Marisa, F. (2025). Prediksi penjualan Warung Kopi OI "
        "menggunakan metode random forest dan XGBoost. <i>JATI (Jurnal Mahasiswa Teknik "
        'Informatika)</i>, <i>9</i>(4), 5796–5802. <a href="https://doi.org/10.36040/jati.v9i4.13922">https://doi.org/10.36040/jati.v9i4.13922</a>'
    ),
    (
        "Panarese, A., Settanni, G., Vitti, V., & Galiano, A. (2022). Developing and preliminary "
        "testing of a machine learning-based platform for sales forecasting using a gradient "
        "boosting approach. <i>Applied Sciences</i>, <i>12</i>(21), 11054. "
        '<a href="https://doi.org/10.3390/app122111054">https://doi.org/10.3390/app122111054</a>'
    ),
    (
        "Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., Blondel, "
        "M., Prettenhofer, P., Weiss, R., Dubourg, V., Vanderplas, J., Passos, A., Cournapeau, D., "
        "Brucher, M., Perrot, M., & Duchesnay, É. (2011). Scikit-learn: Machine learning in Python. "
        "<i>Journal of Machine Learning Research</i>, <i>12</i>, 2825–2830. "
        '<a href="https://jmlr.org/papers/v12/pedregosa11a.html">https://jmlr.org/papers/v12/pedregosa11a.html</a>'
    ),
    (
        "Sattar, M. U., Dattana, V., Hasan, R., Mahmood, S., Khan, H. W., & Hussain, S. (2025). "
        "Enhancing supply chain management: A comparative study of machine learning techniques with "
        "cost–accuracy and ESG-based evaluation for forecasting and risk mitigation. "
        '<i>Sustainability</i>, <i>17</i>(13), 5772. <a href="https://doi.org/10.3390/su17135772">https://doi.org/10.3390/su17135772</a>'
    ),
    (
        "Shaheryar, M. Z., Alharairi, M., Amin, S. H., & Zolfaghari, S. (2026). A machine learning "
        "framework: E-commerce retail sales forecasting with external weather features. "
        '<i>Logistics</i>, <i>10</i>(9), 214. <a href="https://doi.org/10.3390/logistics10090214">https://doi.org/10.3390/logistics10090214</a>'
    ),
    (
        "Shakil, M. A. N., Hossain, M. N., Chowdhury, S. A., Mahmud, S., & Hossain, M. M. (2026). "
        "A predictive analytics-integrated guaranteed service framework for multi-echelon safety "
        "stock optimization. <i>PLOS ONE</i>, <i>21</i>(12), e0363894. "
        '<a href="https://doi.org/10.1371/journal.pone.0363894">https://doi.org/10.1371/journal.pone.0363894</a>'
    ),
    (
        "Sulastri, H., Gustiyandi, Z., & Aradea. (2025). Prediksi penjualan produk menggunakan "
        "algoritma Xtreme Gradient Boosting. <i>Jurnal Rekayasa Teknologi Informasi (JURTI)</i>, "
        '<i>9</i>(1), 20–29. <a href="https://doi.org/10.30872/jurti.v9i1.20419">https://doi.org/10.30872/jurti.v9i1.20419</a>'
    ),
    (
        "Wijaya, H., Hostiadi, D. P., & Triandini, E. (2024). Optimization XGBoost algorithm "
        "using parameter tunning in retail sales prediction. <i>Jurnal Nasional Pendidikan Teknik "
        "Informatika: JANAPATI</i>, <i>13</i>(3), 769–786. "
        '<a href="https://doi.org/10.23887/janapati.v13i3.82214">https://doi.org/10.23887/janapati.v13i3.82214</a>'
    ),
    (
        "Winurputra, R., & Ratnawati, D. E. (2025). Peramalan penjualan produk menggunakan "
        "extreme gradient boosting (XGBoost) dan kerangka kerja CRISP-DM untuk pengoptimalan "
        "manajemen persediaan (Studi kasus: UB Mart). <i>Jurnal Teknologi Informasi dan Ilmu "
        "Komputer (JTIIK)</i>, <i>12</i>(2), 417–428. "
        '<a href="https://doi.org/10.25126/jtiik.2025129451">https://doi.org/10.25126/jtiik.2025129451</a>'
    ),
    (
        "Zhang, M., & Wu, L. (2025). Sales forecasting and data-driven marketing strategies for "
        "e-commerce platforms using XGBoost. <i>International Journal of Intelligent Information "
        "Technologies (IJIIT)</i>, <i>21</i>(1), 1–21. "
        '<a href="https://doi.org/10.4018/IJIIT.382563">https://doi.org/10.4018/IJIIT.382563</a>'
    ),
]


RIS_RECORDS: list[dict[str, object]] = [
    {"TY": "JOUR", "AU": ["Albassam, S.", "Alqahtani, A.", "Alazba, A."], "PY": "2026", "TI": "Retail sales forecasting using tree-based machine learning models: An empirical study of preprocessing configurations and feature ablation", "JO": "Applied Sciences", "VL": "16", "IS": "15", "SP": "7556", "DO": "10.3390/app16157556", "UR": "https://doi.org/10.3390/app16157556"},
    {"TY": "JOUR", "AU": ["Astarani, I. G. A. R.", "Rahayuda, I. G. S."], "PY": "2025", "TI": "Analisis perbandingan XGBoost dan LightGBM dalam prediksi penjualan ritel Walmart Store Sales", "JO": "Jurnal Nasional Teknologi Informasi dan Aplikasinya (JNATIA)", "VL": "3", "IS": "4", "SP": "717", "EP": "728", "DO": "10.24843/JNATIA.2025.v03.i04.p01", "UR": "https://doi.org/10.24843/JNATIA.2025.v03.i04.p01"},
    {"TY": "DATA", "AU": ["BakiTacos"], "PY": "2025", "TI": "Indonesia e-commerce sales & shipping 2023–2025 (Version 6) [Data set]", "PB": "Kaggle", "UR": "https://www.kaggle.com/datasets/bakitacos/indonesia-e-commerce-sales-and-shipping-20232025"},
    {"TY": "CONF", "AU": ["Chen, T.", "Guestrin, C."], "PY": "2016", "TI": "XGBoost: A scalable tree boosting system", "JO": "Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining", "SP": "785", "EP": "794", "PB": "Association for Computing Machinery", "DO": "10.1145/2939672.2939785", "UR": "https://doi.org/10.1145/2939672.2939785"},
    {"TY": "JOUR", "AU": ["Dankorpho, P."], "PY": "2024", "TI": "Sales forecasting for retail business using XGBoost algorithm", "JO": "Journal of Computer Science and Technology Studies", "VL": "6", "IS": "2", "SP": "136", "EP": "141", "DO": "10.32996/jcsts.2024.6.2.15", "UR": "https://doi.org/10.32996/jcsts.2024.6.2.15"},
    {"TY": "JOUR", "AU": ["Ferdinansyah, E. T.", "Roffi, M.", "Ramadhan, R.", "Prasiwiningrum, E."], "PY": "2026", "TI": "Comparative analysis of ARIMA and Facebook Prophet algorithms for e-commerce product sales forecasting", "JO": "Journal Collabits", "VL": "3", "IS": "1", "SP": "87", "EP": "95", "UR": "https://publikasi.mercubuana.ac.id/index.php/collabits/article/view/37651"},
    {"TY": "JOUR", "AU": ["Friedman, J. H."], "PY": "2001", "TI": "Greedy function approximation: A gradient boosting machine", "JO": "The Annals of Statistics", "VL": "29", "IS": "5", "SP": "1189", "EP": "1232", "DO": "10.1214/aos/1013203451", "UR": "https://doi.org/10.1214/aos/1013203451"},
    {"TY": "BOOK", "AU": ["Hyndman, R. J.", "Athanasopoulos, G."], "PY": "2021", "TI": "Forecasting: Principles and practice (3rd ed.)", "PB": "OTexts", "UR": "https://otexts.com/fpp3/"},
    {"TY": "JOUR", "AU": ["Ibrahim, A. N.", "Nada, D. Q.", "Nurdiansyah, R.", "Andoko"], "PY": "2026", "TI": "Optimization of XGBoost hyperparameters using three-dimensional learning AVOA for retail demand prediction", "JO": "Jurnal Teknik Industri", "VL": "28", "IS": "1", "SP": "1", "EP": "12", "DO": "10.9744/jti.28.1.1-12", "UR": "https://doi.org/10.9744/jti.28.1.1-12"},
    {"TY": "JOUR", "AU": ["Nagadevi, S.", "Abirami, G.", "Vidhya, R.", "Selvakumar, S.", "Vijayalakshmi, C."], "PY": "2025", "TI": "XGBoost-based demand forecasting in supply chain management using machine learning algorithm", "JO": "International Journal of Interactive Mobile Technologies (iJIM)", "VL": "19", "IS": "18", "SP": "161", "EP": "174", "DO": "10.3991/ijim.v19i18.57253", "UR": "https://doi.org/10.3991/ijim.v19i18.57253"},
    {"TY": "JOUR", "AU": ["Nurak, Y. M.", "Iriananda, S. W.", "Marisa, F."], "PY": "2025", "TI": "Prediksi penjualan Warung Kopi OI menggunakan metode random forest dan XGBoost", "JO": "JATI (Jurnal Mahasiswa Teknik Informatika)", "VL": "9", "IS": "4", "SP": "5796", "EP": "5802", "DO": "10.36040/jati.v9i4.13922", "UR": "https://doi.org/10.36040/jati.v9i4.13922"},
    {"TY": "JOUR", "AU": ["Panarese, A.", "Settanni, G.", "Vitti, V.", "Galiano, A."], "PY": "2022", "TI": "Developing and preliminary testing of a machine learning-based platform for sales forecasting using a gradient boosting approach", "JO": "Applied Sciences", "VL": "12", "IS": "21", "SP": "11054", "DO": "10.3390/app122111054", "UR": "https://doi.org/10.3390/app122111054"},
    {"TY": "JOUR", "AU": ["Pedregosa, F.", "Varoquaux, G.", "Gramfort, A.", "Michel, V.", "Thirion, B.", "Grisel, O.", "Blondel, M.", "Prettenhofer, P.", "Weiss, R.", "Dubourg, V.", "Vanderplas, J.", "Passos, A.", "Cournapeau, D.", "Brucher, M.", "Perrot, M.", "Duchesnay, É."], "PY": "2011", "TI": "Scikit-learn: Machine learning in Python", "JO": "Journal of Machine Learning Research", "VL": "12", "SP": "2825", "EP": "2830", "UR": "https://jmlr.org/papers/v12/pedregosa11a.html"},
    {"TY": "JOUR", "AU": ["Sattar, M. U.", "Dattana, V.", "Hasan, R.", "Mahmood, S.", "Khan, H. W.", "Hussain, S."], "PY": "2025", "TI": "Enhancing supply chain management: A comparative study of machine learning techniques with cost-accuracy and ESG-based evaluation for forecasting and risk mitigation", "JO": "Sustainability", "VL": "17", "IS": "13", "SP": "5772", "DO": "10.3390/su17135772", "UR": "https://doi.org/10.3390/su17135772"},
    {"TY": "JOUR", "AU": ["Shaheryar, M. Z.", "Alharairi, M.", "Amin, S. H.", "Zolfaghari, S."], "PY": "2026", "TI": "A machine learning framework: E-commerce retail sales forecasting with external weather features", "JO": "Logistics", "VL": "10", "IS": "9", "SP": "214", "DO": "10.3390/logistics10090214", "UR": "https://doi.org/10.3390/logistics10090214"},
    {"TY": "JOUR", "AU": ["Shakil, M. A. N.", "Hossain, M. N.", "Chowdhury, S. A.", "Mahmud, S.", "Hossain, M. M."], "PY": "2026", "TI": "A predictive analytics-integrated guaranteed service framework for multi-echelon safety stock optimization", "JO": "PLOS ONE", "VL": "21", "IS": "12", "SP": "e0363894", "DO": "10.1371/journal.pone.0363894", "UR": "https://doi.org/10.1371/journal.pone.0363894"},
    {"TY": "JOUR", "AU": ["Sulastri, H.", "Gustiyandi, Z.", "Aradea"], "PY": "2025", "TI": "Prediksi penjualan produk menggunakan algoritma Xtreme Gradient Boosting", "JO": "Jurnal Rekayasa Teknologi Informasi (JURTI)", "VL": "9", "IS": "1", "SP": "20", "EP": "29", "DO": "10.30872/jurti.v9i1.20419", "UR": "https://doi.org/10.30872/jurti.v9i1.20419"},
    {"TY": "JOUR", "AU": ["Wijaya, H.", "Hostiadi, D. P.", "Triandini, E."], "PY": "2024", "TI": "Optimization XGBoost algorithm using parameter tunning in retail sales prediction", "JO": "Jurnal Nasional Pendidikan Teknik Informatika: JANAPATI", "VL": "13", "IS": "3", "SP": "769", "EP": "786", "DO": "10.23887/janapati.v13i3.82214", "UR": "https://doi.org/10.23887/janapati.v13i3.82214"},
    {"TY": "JOUR", "AU": ["Winurputra, R.", "Ratnawati, D. E."], "PY": "2025", "TI": "Peramalan penjualan produk menggunakan extreme gradient boosting (XGBoost) dan kerangka kerja CRISP-DM untuk pengoptimalan manajemen persediaan (Studi kasus: UB Mart)", "JO": "Jurnal Teknologi Informasi dan Ilmu Komputer (JTIIK)", "VL": "12", "IS": "2", "SP": "417", "EP": "428", "DO": "10.25126/jtiik.2025129451", "UR": "https://doi.org/10.25126/jtiik.2025129451"},
    {"TY": "JOUR", "AU": ["Zhang, M.", "Wu, L."], "PY": "2025", "TI": "Sales forecasting and data-driven marketing strategies for e-commerce platforms using XGBoost", "JO": "International Journal of Intelligent Information Technologies (IJIIT)", "VL": "21", "IS": "1", "SP": "1", "EP": "21", "DO": "10.4018/IJIIT.382563", "UR": "https://doi.org/10.4018/IJIIT.382563"},
]


def write_ris_file(path: str) -> None:
    lines: list[str] = []
    for rec in RIS_RECORDS:
        lines.append(f"TY  - {rec['TY']}")
        for au in rec["AU"]:
            lines.append(f"AU  - {au}")
        lines.append(f"PY  - {rec['PY']}")
        lines.append(f"TI  - {rec['TI']}")
        for key in ("JO", "VL", "IS", "SP", "EP", "PB", "DO", "UR"):
            if key in rec:
                lines.append(f"{key}  - {rec[key]}")
        lines.append("ER  - ")
        lines.append("")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


# ==============================================================================
# FRONT MATTER, CHAPTER SPLICERS & RELS UPDATER
# ==============================================================================

def update_toc_entry_line(p_template: ET.Element, anchor: str, title_text: str, page_hint: str) -> ET.Element:
    np = deepcopy(p_template)
    # Remove any non-hyperlink fldChar wrappers if cloned from first entry
    fld_beg = [c for c in list(np) if c.tag == wtag("r") and c.find(wtag("fldChar")) is not None]
    for r in fld_beg:
        np.remove(r)
    for r in [c for c in list(np) if c.tag == wtag("r") and c.find(wtag("instrText")) is not None]:
        np.remove(r)
    hl = np.find(wtag("hyperlink"))
    if hl is not None:
        hl.set(wtag("anchor"), anchor)
        ts = hl.findall(f".//{wtag('t')}")
        if ts:
            ts[0].text = title_text
        if len(ts) >= 2:
            ts[-1].text = page_hint
        for it in hl.findall(f".//{wtag('instrText')}"):
            if it.text and "PAGEREF" in it.text:
                it.text = f" PAGEREF {anchor} \\h "
        # Ensure upright non-bold uniform font inside TOC hyperlink display
        for r in hl.findall(wtag("r")):
            rPr = r.find(wtag("rPr"))
            if rPr is not None:
                for tag in ("b", "bCs", "i", "iCs"):
                    el = rPr.find(wtag(tag))
                    if el is not None:
                        rPr.remove(el)
    return np


def update_front_matter(body: ET.Element) -> None:
    ch = list(body)

    # 1. Cover & Halaman Judul (4 balanced lines)
    replace_p_content(ch[3], JUDUL_COVER_MARKUP, size_half_pt=28, bold=True, jc="center")
    replace_p_content(ch[15], NAMA_UPPER, size_half_pt=28, bold=True, jc="center", strip_tabs=True)
    replace_p_content(ch[16], NIM, size_half_pt=28, bold=True, jc="center", strip_tabs=True)

    replace_p_content(ch[32], JUDUL_COVER_MARKUP, size_half_pt=28, bold=True, jc="center")
    replace_p_content(ch[46], NAMA_UPPER, size_half_pt=28, bold=True, jc="center", strip_tabs=True)
    replace_p_content(ch[47], NIM, size_half_pt=28, bold=True, jc="center", strip_tabs=True)

    # 2. Pernyataan Karya Sendiri
    for tr in ch[65].findall(wtag("tr")):
        tcs = tr.findall(wtag("tc"))
        if len(tcs) >= 3:
            k = el_text(tcs[0])
            if k == "Nama":
                set_cell_text(tcs[2], NAMA_TITLE)
            elif k == "NIM":
                set_cell_text(tcs[2], NIM)
            elif "Fakultas" in k:
                normalize_cell_black(tcs[2])

    replace_p_content(
        ch[69],
        f"“{JUDUL_TITLE_CASE_MARKUP}” adalah hasil karya saya sendiri, tidak mengandung unsur "
        "plagiarisme, pelanggaran hak cipta, atau konten ilegal dalam bentuk apa pun dan tidak "
        "melanggar hukum atau hak pihak mana pun.",
        size_half_pt=24, jc="both", line=288,
    )
    replace_p_content(ch[77], TANGGAL_PLACEHOLDER, size_half_pt=24, jc="right")
    replace_p_content(ch[83], NAMA_TITLE, size_half_pt=24)

    # Fix Turnitin placeholder imperative verb ("Masukan" -> "Masukkan")
    for t_el in ch[89].iter(wtag("t")):
        if t_el.text and "Masukan" in t_el.text:
            t_el.text = t_el.text.replace("Masukan", "Masukkan")

    # 3. Halaman Persetujuan (remove dummy ink signatures cleanly!)
    rows_96 = ch[96].findall(wtag("tr"))
    if rows_96:
        tcs_96_0 = rows_96[0].findall(wtag("tc"))
        if tcs_96_0:
            set_cell_text(
                tcs_96_0[0],
                "Yang bertanda tangan di bawah ini menyatakan bahwa proposal penelitian dari mahasiswa:",
                bold=False,
            )
    for tr in rows_96:
        tcs = tr.findall(wtag("tc"))
        if len(tcs) >= 3:
            k = el_text(tcs[0])
            if k == "Nama":
                set_cell_text(tcs[2], NAMA_TITLE)
            elif k == "NIM":
                set_cell_text(tcs[2], NIM)
            elif "Fakultas" in k:
                normalize_cell_black(tcs[2])
            elif "Judul" in k:
                set_cell_text(tcs[2], JUDUL_TITLE_CASE_MARKUP)

    replace_p_content(ch[100], TANGGAL_PLACEHOLDER, size_half_pt=24, jc="center", strip_tabs=True)

    rows_105 = ch[105].findall(wtag("tr"))
    if len(rows_105) >= 3:
        r0_tcs = rows_105[0].findall(wtag("tc"))
        rebuild_signature_header_cell(r0_tcs[0], "Dosen Pembimbing", blank_lines=3, jc="center")
        rebuild_signature_header_cell(r0_tcs[1], "Dosen Pengampu Kelas", blank_lines=3, jc="center")
        set_cell_text(rows_105[1].findall(wtag("tc"))[0], "Ida Farida", jc="center", bold=True)
        set_cell_text(rows_105[1].findall(wtag("tc"))[1], "Sabar Rudiarto, M.Kom.", jc="center", bold=True)
        set_cell_text(rows_105[2].findall(wtag("tc"))[0], "NIDN/NUPTK: ........................", jc="center")
        set_cell_text(rows_105[2].findall(wtag("tc"))[1], "NIDN/NUPTK: ........................", jc="center")

    # 4. Halaman Pengesahan (remove dummy signatures, fix duplicate Kaprodi text, fit on 1 page)
    for tr in ch[117].findall(wtag("tr")):
        tcs = tr.findall(wtag("tc"))
        if len(tcs) >= 3:
            k = el_text(tcs[0])
            if k == "Nama":
                set_cell_text(tcs[2], NAMA_TITLE)
            elif k == "NIM":
                set_cell_text(tcs[2], NIM)
            elif "Fakultas" in k:
                normalize_cell_black(tcs[2])
            elif "Judul" in k:
                set_cell_text(tcs[2], JUDUL_TITLE_CASE_MARKUP)

    replace_p_content(
        ch[119],
        "Telah berhasil dipertahankan pada seminar proposal tanggal ........................ "
        "dan diterima sebagai bagian persyaratan yang diperlukan untuk memperoleh gelar Sarjana "
        "pada Program Studi Teknik Informatika, Fakultas Ilmu Komputer, Universitas Mercu Buana.",
        size_half_pt=24, jc="both",
    )

    rows_126 = ch[126].findall(wtag("tr"))
    for tr in rows_126:
        for tc in tr.findall(wtag("tc")):
            strip_graphics_from_cell(tc)
    if len(rows_126) >= 6:
        set_cell_text(rows_126[0].findall(wtag("tc"))[0], "Pembimbing", jc="center", bold=False)
        set_cell_text(rows_126[4].findall(wtag("tc"))[0], "Ida Farida", jc="center", bold=True)
        set_cell_text(rows_126[5].findall(wtag("tc"))[0], "NIDN/NUPTK: ........................", jc="center")

    replace_p_content(ch[128], TANGGAL_PLACEHOLDER, size_half_pt=24, jc="center", strip_tabs=True)

    rows_132 = ch[132].findall(wtag("tr"))
    if len(rows_132) >= 3:
        r0_tcs = rows_132[0].findall(wtag("tc"))
        rebuild_signature_header_cell(r0_tcs[0], "Dekan Fakultas Ilmu Komputer", blank_lines=3, jc="center")
        rebuild_signature_header_cell(r0_tcs[1], "Ketua Program Studi Teknik Informatika", blank_lines=3, jc="center")
        set_cell_text(rows_132[1].findall(wtag("tc"))[0], "Dr. Bambang Jokonowo, S.Si., MTI", jc="center", bold=False)
        set_cell_text(rows_132[1].findall(wtag("tc"))[1], "Wawan Gunawan, S.Kom., M.T., M.Kom.", jc="center", bold=False)
        set_cell_text(rows_132[2].findall(wtag("tc"))[0], "NIDN/NUPTK: 0320037002", jc="center")
        set_cell_text(rows_132[2].findall(wtag("tc"))[1], "NIDN/NUPTK: 0424108104", jc="center")

    # Trim one blank signature row inside ch[126] (row index 3) + redundant empty paragraphs so Pengesahan fits 1 page
    if len(rows_126) >= 6:
        ch[126].remove(rows_126[3])

    # 5. Kata Pengantar (tighten gently to fit cleanly on 1 single page)
    replace_p_content(
        ch[139],
        "Puji syukur saya panjatkan kepada Tuhan Yang Maha Esa, karena atas berkat dan rahmat-Nya "
        f"saya dapat menyelesaikan Proposal Penelitian berjudul “{JUDUL_TITLE_CASE_MARKUP}”. "
        "Penulisan Proposal Penelitian ini dilakukan dalam rangka memenuhi salah satu syarat untuk "
        "seminar proposal serta mencapai gelar Sarjana Komputer pada Program Studi Teknik Informatika, "
        "Fakultas Ilmu Komputer, Universitas Mercu Buana. Saya menyadari bahwa tanpa bantuan dan "
        "bimbingan dari berbagai pihak, sangatlah sulit bagi saya untuk menyelesaikan Proposal "
        "Penelitian ini. Oleh karena itu, saya mengucapkan terima kasih kepada:",
        size_half_pt=24, jc="both", line=288, after=40,
    )
    for idx_kp in (140, 141, 142):
        replace_p_content(ch[idx_kp], el_text(ch[idx_kp]), size_half_pt=24, jc="both", line=288, after=30)
    replace_p_content(
        ch[144],
        "Ibu Ida Farida selaku Dosen Pembimbing Proposal Penelitian yang telah memberikan arahan, "
        "koreksi, masukan berharga, waktu, dan pikiran dalam penyusunan proposal ini.",
        size_half_pt=24, jc="both", line=288, after=30,
    )
    kp_pengampu = deepcopy(ch[144])
    replace_p_content(
        kp_pengampu,
        "Bapak Sabar Rudiarto, M.Kom. selaku Dosen Pengampu Mata Kuliah Capstone Project yang telah "
        "membimbing serta memberikan arahan teknis dalam pelaksanaan proyek.",
        size_half_pt=24, jc="both", line=288, after=30,
    )
    replace_p_content(
        ch[145],
        "Kedua orang tua saya beserta keluarga yang selalu memberikan doa dan dukungan selama saya "
        "menjalani masa studi sebagai mahasiswa Universitas Mercu Buana.",
        size_half_pt=24, jc="both", line=288, after=30,
    )
    kp_team = deepcopy(ch[144])
    replace_p_content(
        kp_team,
        "Rekan satu tim Capstone Project (Agung Ramadany dan Hisyam Abdullah) serta semua pihak yang "
        "telah membantu hingga Proposal Penelitian ini dapat diselesaikan.",
        size_half_pt=24, jc="both", line=288, after=40,
    )
    replace_p_content(
        ch[147],
        "Akhir kata, saya berharap Tuhan Yang Maha Esa berkenan membalas segala kebaikan semua pihak "
        "yang telah membantu. Semoga Proposal Penelitian ini membawa manfaat bagi pengembangan "
        "ilmu pengetahuan.",
        size_half_pt=24, jc="both", line=288, after=120,
    )
    replace_p_content(ch[152], TANGGAL_PLACEHOLDER, size_half_pt=24, jc="right")
    replace_p_content(ch[155], NAMA_TITLE, size_half_pt=24, jc="right")

    # 6. Abstrak (ID) & Abstract (EN)
    abstrak_id = (
        "Pengelolaan persediaan pada platform perdagangan elektronik (<i>e-commerce</i>) sering "
        "menghadapi fluktuasi permintaan antarkategori yang tajam akibat pembelian partai besar "
        "maupun lonjakan promo berkala, sehingga berisiko memicu kekosongan stok (<i>stockout</i>) "
        "atau penumpukan barang (<i>overstock</i>). Penelitian ini bertujuan mengembangkan model "
        "prediksi penjualan mingguan multi-kategori menggunakan algoritma <i>Extreme Gradient "
        "Boosting</i> (XGBoost) untuk mendukung perencanaan persediaan yang terukur. Dataset "
        "bersumber dari catatan transaksi riil <i>e-commerce</i> Indonesia selama 24 bulan "
        "(Desember 2023 hingga November 2025) sebanyak 26.258 baris item mentah yang mencakup "
        "20.848 pesanan unik pada 38 kategori produk. Pada tahap pengolahan data mentah menuju "
        "data bersih, dilakukan penyaringan 32 kolom tambahan bermuatan informasi pribadi (PII) pada "
        "berkas September 2024, pemulihan cap waktu pemesanan yang hilang pada 1.980 pesanan unik "
        "(2.434 baris item) melalui atribut waktu pengaturan pengiriman, serta pemisahan 2.830 pesanan "
        "batal sehingga diperoleh 22.733 baris item aktif berjumlah 44.783 unit. Sepuluh kategori "
        "produk utama kemudian diagregasi secara mingguan menjadi 105 minggu kalender atau 97 minggu "
        "efektif pascainisialisasi <i>lag</i> 8 minggu (970 observasi panel). Model "
        "<i>XGBRegressor</i> dilatih menggunakan transformasi target logaritmik (<i>log1p</i>) "
        "serta 11 fitur kalender dan temporal bebas kebocoran data pada pembagian kronologis 80:20 "
        "(780 observasi latih dan 190 observasi uji), lalu dievaluasi dengan metrik R<sup>2</sup>, "
        "MAE, dan RMSE. Proyeksi rekursif empat minggu ke depan selanjutnya dihubungkan ke kalkulator "
        "target pembelian ulang yang mengakomodasi cadangan pengaman (<i>safety stock</i> 5% sampai "
        "40%) dan pengali empiris promo tanggal kembar (+13%) pada antarmuka <i>web dashboard</i> "
        "berbasis Laravel."
    )
    abstract_en = (
        "Inventory planning on <i>e-commerce</i> platforms frequently suffers from sharp "
        "multi-category demand volatility driven by bulk wholesale orders and periodic promotional "
        "events, creating substantial risks of costly stockouts or overstocking. This research "
        "aims to develop a weekly multi-category sales forecasting model based on <i>Extreme "
        "Gradient Boosting</i> (XGBoost) to support structured restocking decisions. The study "
        "utilizes 24 months of Indonesian <i>e-commerce</i> transaction records (December 2023 to "
        "November 2025) comprising 26,258 raw item rows across 20,848 unique orders and 38 product "
        "categories. During the raw-to-clean data processing pipeline, 32 supplementary raw columns "
        "containing personal identifiable information (PII) in the September 2024 export are "
        "removed, missing order timestamps across 1,980 unique orders (2,434 item rows) are "
        "recovered via shipping arrangement timestamps, and 2,830 cancelled orders are excluded to "
        "yield 22,733 active item rows totaling 44,783 sold units. The top ten categories are "
        "resampled weekly across 105 calendar weeks, producing 97 effective weeks or 970 panel "
        "observations after 8-week lag initialization. An <i>XGBRegressor</i> model is trained on a "
        "logarithmic <i>log1p</i> target scale with 11 leakage-free calendar, lag, and shifted "
        "rolling features using an 80:20 chronological split (780 training and 190 testing "
        "observations), evaluated via R<sup>2</sup>, MAE, and RMSE. Finally, four-week recursive "
        "forecasts are integrated into a Laravel-based web dashboard featuring a restock "
        "calculator with 5%–40% safety stock buffers and an empirically derived +13% double-date "
        "promotional multiplier."
    )
    replace_p_content(ch[157], JUDUL_COVER_MARKUP.replace("\n", " "), size_half_pt=24, bold=True, jc="center")
    replace_p_content(ch[159], NAMA_UPPER, size_half_pt=24, bold=True, jc="center")
    replace_p_content(ch[163], abstrak_id, size_half_pt=24, jc="both", line=240)
    replace_p_content(
        ch[166],
        "<b>Kata kunci:</b> Peramalan Penjualan, <i>E-Commerce</i>, XGBoost, Transformasi Logaritmik, "
        "Perencanaan Persediaan.",
        size_half_pt=24, jc="both", line=240,
    )

    replace_p_content(ch[169], JUDUL_EN_UPPER.replace("\n", " "), size_half_pt=24, bold=True, jc="center")
    replace_p_content(ch[171], NAMA_UPPER, size_half_pt=24, bold=True, jc="center")
    replace_p_content(ch[177], abstract_en, size_half_pt=24, italic=True, jc="both", line=240)
    replace_p_content(
        ch[179],
        "<b><i>Keywords:</i></b> <i>Sales Forecasting, E-Commerce, XGBoost, Logarithmic Transformation, "
        "Inventory Planning.</i>",
        size_half_pt=24, jc="both", line=240,
    )

    # 7. Cached Daftar Tabel (upright, includes Tabel 2.2 & updated Tabel 3.1-3.4 titles)
    dt_p188 = ch[188]
    hl_188 = dt_p188.find(wtag("hyperlink"))
    if hl_188 is not None:
        for r in hl_188.findall(wtag("r")):
            rPr = r.find(wtag("rPr"))
            if rPr is not None:
                for tag in ("b", "bCs"):
                    el = rPr.find(wtag(tag))
                    if el is not None:
                        rPr.remove(el)
    t22_entry = update_toc_entry_line(
        ch[189], "_Toc247917499",
        "Tabel 2.2 Pemetaan Celah Penelitian (Research Gap) dan Posisi Penelitian Usulan", "19",
    )
    update_toc_entry_line_inplace(ch[189], "Tabel 3.1 Instrumen Penelitian", "24")
    update_toc_entry_line_inplace(ch[190], "Tabel 3.2 Spesifikasi Perangkat Keras (Hardware)", "24")
    update_toc_entry_line_inplace(ch[191], "Tabel 3.3 Spesifikasi Perangkat Lunak (Software)", "24")
    update_toc_entry_line_inplace(ch[192], "Tabel 3.4 Timeline Penelitian", "29")

    # 8. Cached Daftar Gambar (clean title for Gambar 3.1)
    update_toc_entry_line_inplace(ch[218], "Gambar 3.1 Desain Penelitian", "22")
    update_toc_entry_line_inplace(ch[219], "Gambar 3.2 Tahapan Penelitian", "26")

    # 9. Section Break Fix before BAB I (eliminates blank page 17 cleanly!)
    compact_section_break_p(ch[224])
    set_page_break_before_val(ch[225], "0")

    # Apply removals
    rm_indices = (
        4, 17, 33, 48,                # Template font-size hints on Cover & Halaman Judul
        115, 116, 121, 122, 123, 130, 133,  # Excess Pengesahan blank lines (fixes blank page vi)
        137, 138, 149, 150, 151,      # Excess Kata Pengantar blank lines (fits on 1 page)
        *range(194, 216),             # Excess blank lines after Daftar Tabel
    )
    for idx_rm in rm_indices:
        body.remove(ch[idx_rm])

    # Apply insertions
    body.insert(list(body).index(ch[144]) + 1, kp_pengampu)
    body.insert(list(body).index(ch[145]) + 1, kp_team)
    body.insert(list(body).index(ch[188]) + 1, t22_entry)


def update_toc_entry_line_inplace(p: ET.Element, new_title: str, page_hint: str) -> None:
    hl = p.find(wtag("hyperlink"))
    if hl is None:
        return
    ts = hl.findall(f".//{wtag('t')}")
    if ts:
        ts[0].text = new_title
    if len(ts) >= 2:
        ts[-1].text = page_hint


def replace_chapter_sections(
    body: ET.Element,
    section_map: dict[str, list[ET.Element]],
    start_heading_prefix: str,
    end_heading_prefix: str,
) -> None:
    children = list(body)
    start_idx = find_index_by_prefix(children, start_heading_prefix, style="Heading1")
    end_idx = find_index_by_prefix(children, end_heading_prefix, style="Heading1")

    h2_list: list[tuple[int, str]] = []
    for i in range(start_idx + 1, end_idx):
        el = children[i]
        if el.tag == wtag("p"):
            ps = el.find(f"./{wtag('pPr')}/{wtag('pStyle')}")
            if ps is not None and ps.get(wtag("val")) == "Heading2":
                h2_list.append((i, " ".join(el_text(el).split())))

    if [t for _, t in h2_list] != list(section_map.keys()):
        raise RuntimeError(
            f"Heading2 mismatch under {start_heading_prefix}: "
            f"found {[t for _, t in h2_list]}, expected {list(section_map.keys())}"
        )

    rebuilt: list[ET.Element] = []
    for idx, title in h2_list:
        h2_el = children[idx]
        # Clean accidental double space in template Heading2 e.g. 'Kontribusi  Terhadap...'
        if title == "Kontribusi Terhadap Bidang Teknologi Informasi":
            for t in h2_el.findall(f".//{wtag('t')}"):
                if t.text and "  " in t.text:
                    t.text = " ".join(t.text.split()) + (" " if t.text.endswith(" ") else "")
        elif title == "Gap Penelitian":
            for r in h2_el.findall(wtag("r")):
                r_txt = "".join(t.text or "" for t in r.findall(wtag("t")))
                if "Gap" in r_txt:
                    rPr = r.find(wtag("rPr"))
                    if rPr is None:
                        rPr = ET.Element(wtag("rPr"))
                        r.insert(0, rPr)
                    if rPr.find(wtag("i")) is None:
                        ET.SubElement(rPr, wtag("i"))
                    if rPr.find(wtag("iCs")) is None:
                        ET.SubElement(rPr, wtag("iCs"))
        rebuilt.append(h2_el)
        rebuilt.extend(section_map[title])

    for el in children[start_idx + 1 : end_idx]:
        body.remove(el)
    ins_pos = list(body).index(children[start_idx]) + 1
    for off, el in enumerate(rebuilt):
        body.insert(ins_pos + off, el)


def replace_daftar_pustaka(body: ET.Element, link_registry: HyperlinkRegistry) -> None:
    children = list(body)
    start_idx = find_index_by_prefix(children, "DAFTAR PUSTAKA", style="Heading1")
    end_idx = find_index_by_prefix(children, "LAMPIRAN", style="Heading1")

    bib_els = [
        make_p(
            ref,
            jc="left",
            size_half_pt=24,
            color="000000",
            line=360,
            before=0,
            after=120,
            left_indent=720,
            hanging=720,
            keep_lines=True,
            widow_control=False,
            link_registry=link_registry,
        )
        for ref in BIBLIOGRAPHY_APA7
    ]

    for el in children[start_idx + 1 : end_idx]:
        body.remove(el)
    ins_pos = list(body).index(children[start_idx]) + 1
    for off, el in enumerate(bib_els):
        body.insert(ins_pos + off, el)


def enable_update_fields(settings_bytes: bytes) -> bytes:
    xml_decl, orig_open = register_all_namespaces(settings_bytes)
    root = ET.fromstring(settings_bytes)
    uf = root.find(wtag("updateFields"))
    if uf is None:
        uf = ET.Element(wtag("updateFields"))
        uf.set(wtag("val"), "true")
        root.insert(0, uf)
    else:
        uf.set(wtag("val"), "true")
    return serialize_preserving_root(root, xml_decl, orig_open)


def update_document_rels(rels_bytes: bytes, link_registry: HyperlinkRegistry) -> bytes:
    """Remove unused template ink/signature rels and dead placeholders, add external hyperlinks."""
    ET.register_namespace("", RELS_NS)
    root = ET.fromstring(rels_bytes)
    drop_rids = {"rId12", "rId13", "rId14", "rId15", "rId16", "rId17", "rId20", "rId21"}
    for rel in list(root):
        if rel.attrib.get("Id") in drop_rids:
            root.remove(rel)
    for url, rid in link_registry.url_to_rid.items():
        r = ET.SubElement(root, f"{{{RELS_NS}}}Relationship")
        r.set("Id", rid)
        r.set("Type", HYPERLINK_REL_TYPE)
        r.set("Target", url)
        r.set("TargetMode", "External")
    xml_decl = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\r\n'
    return (xml_decl + ET.tostring(root, encoding="unicode")).encode("utf-8")


def verify_outputs(docx_path: str, ris_path: str) -> None:
    with zipfile.ZipFile(docx_path, "r") as z:
        for name in z.namelist():
            if name.endswith(".xml") or name.endswith(".rels"):
                ET.fromstring(z.read(name))
        doc_bytes = z.read("word/document.xml")
        set_bytes = z.read("word/settings.xml")
        rels_bytes = z.read("word/_rels/document.xml.rels")

    doc_str = doc_bytes.decode("utf-8")
    set_str = set_bytes.decode("utf-8")
    assert not re.search(r"\bns\d+:", doc_str), "Found ns0/ns1 namespace leakage in document.xml"
    assert not re.search(r"\bns\d+:", set_str), "Found ns0/ns1 namespace leakage in settings.xml"
    assert "<w:updateFields" in set_str, "Missing <w:updateFields> in settings.xml"

    root = ET.fromstring(doc_bytes)
    body = root.find(wtag("body"))
    assert body is not None

    assert root.find(f".//{wtag('lastRenderedPageBreak')}") is None, "Found stray lastRenderedPageBreak"

    all_text = "".join(t.text or "" for t in body.iter(wtag("t")))
    forbidden = [
        "Kontribusi Individu",
        "CONTOH FORMAT",
        "41523100100",
        "Lorem",
        "At vero eos",
        "30 Agustus 2025",
        "StudiTeknik",
        "(Ukuran: 14",
        "—",
        "&amp;",
        "\\frac",
        "\\sum",
        "IMPLEMENTASI PENULISAN PROPOSAL PENELITIAN",
        "10.22441/collabits.v3i1.37651",
        "Alur MPTI",
        "Yolov10",
        "Helm Safety",
        "Redmi Note",
        "Windows 11",
        "Google Colab",
        "implementasi penulisan laporan tugas akhir",
        "Menyederhanakan Proses Penulisan",
        "Pembuatana",
        "apapun",
        "manapun",
        "Masukan halaman",
        "dibawah ini",
        "mahasiswa :",
        "Sarjana Teknik Informatika",
        "bersales",
        "kontinyu",
        "horison",
        "dirincikan",
        "Berisikan",
        "penelitian kami",
        "proyek kami",
        "tim kami",
        "Rp 1.045",
        "di mana ",
        "non-linear",
        "non-negatif",
        "pasca-inisialisasi",
        "pasca-sanitasi",
        "pra-pembersihan",
        "pra-bersih",
        "antar-kategori",
        "sub-sampel",
    ]
    for bad in forbidden:
        assert bad not in all_text, f"Forbidden string still present: {bad!r}"
    assert not re.search(r"&#?\w+;", all_text), "Found raw HTML/XML entity inside document text"

    required = [
        "26.258", "20.848", "17.768", "2.830", "250", "22.733", "44.783",
        "970", "780", "190", "1.980", "2.434", "32", "28 Januari 2024",
        "Journal Collabits",
        "https://publikasi.mercubuana.ac.id/",
        "https://jmlr.org/papers/v12/pedregosa11a.html",
        "https://www.kaggle.com/datasets/bakitacos/indonesia-e-commerce-sales-and-shipping-20232025",
        "BakiTacos, 2025",
        "Sattar et al., 2025",
        "Ida Farida", "Sabar Rudiarto, M.Kom.",
        "Apple M2", "macOS 26.3", "XGBoost", "Laravel",
        "BAB III", "BAB IV", "LAMPIRAN",
    ]
    for req in required:
        assert req in all_text, f"Required string missing: {req!r}"

    for eq_num in [f"(2.{k})" for k in range(1, 9)]:
        assert eq_num in all_text, f"Missing equation number {eq_num}"

    # Verify NO table in Tabel 2.1, 2.2, 3.1..3.4, or Equations has <w:shd> or <w:tblpPr>
    tables = body.findall(wtag("tbl"))
    checked_content_tables = 0
    for tbl in tables:
        t_txt = el_text(tbl)
        is_target_table = any(
            marker in t_txt
            for marker in (
                "Journal Collabits",
                "Kualitas Data Mentah & Privasi",
                "Dataset Transaksi E-Commerce",
                "Apple Silicon arm64",
                "Visual Studio Code & Git",
                "LINIMASA PELAKSANAAN PENELITIAN",
            )
        )
        if is_target_table:
            checked_content_tables += 1
            assert tbl.find(f".//{wtag('shd')}") is None, f"Data table must have ZERO shading: {t_txt[:40]}"
            assert tbl.find(f".//{wtag('tblpPr')}") is None, f"Data table must have NO floating tblpPr: {t_txt[:40]}"
    assert checked_content_tables == 6, f"Expected 6 data tables checked, got {checked_content_tables}"

    # Verify zero dummy template ink/sig graphic refs remain in document.xml
    for dead_rid in ("rId12", "rId13", "rId14", "rId15", "rId16", "rId17", "rId20", "rId21"):
        assert f'"{dead_rid}"' not in doc_str, f"Found dead relationship ref {dead_rid}"
    for active_rid in ("rId8", "rId11", "rId22", "rId23", "rId24"):
        assert f'"{active_rid}"' in doc_str, f"Missing expected image/link ref {active_rid}"

    # Verify external hyperlink relationships exist for every external <w:hyperlink r:id="...">
    rels_root = ET.fromstring(rels_bytes)
    rel_map = {r.attrib["Id"]: r.attrib["Target"] for r in rels_root}
    ext_hl_ids = [
        hl.get(qname(R_NS, "id"))
        for hl in body.findall(f".//{wtag('hyperlink')}")
        if hl.get(qname(R_NS, "id")) is not None
    ]
    assert len(ext_hl_ids) == 36, f"Expected 36 external hyperlinks (15 T2.1 + 20 Bib + 1 Turnitin), got {len(ext_hl_ids)}"
    for rid in ext_hl_ids:
        assert rid in rel_map, f"Missing relationship target for hyperlink {rid}"

    # Verify section break pPr child order before BAB I
    children = list(body)
    bab1_idx = find_index_by_prefix(children, "BAB I PENDAHULUAN", style="Heading1")
    sb_pPr = children[bab1_idx - 1].find(wtag("pPr"))
    assert sb_pPr is not None and list(sb_pPr)[-1].tag == wtag("sectPr"), "sectPr must be last child of pPr"
    pbb = children[bab1_idx].find(f"./{wtag('pPr')}/{wtag('pageBreakBefore')}")
    assert pbb is not None and pbb.get(wtag("val")) == "0", "BAB I must have pageBreakBefore='0'"

    # Verify Caption SEQ resets for Tabel (2.1, 3.1) and Gambar (3.1)
    instrs = [it.text for it in body.iter(wtag("instrText")) if it.text]
    assert " SEQ Tabel \\* ARABIC \\r 1 " in instrs, "Missing Tabel SEQ reset"
    assert " SEQ Gambar \\* ARABIC \\r 1 " in instrs, "Missing Gambar SEQ reset"

    with open(ris_path, encoding="utf-8") as f:
        ris_txt = f.read()
    er_cnt = ris_txt.count("ER  - ")
    assert er_cnt == 20, f"Expected 20 RIS entries, got {er_cnt}"
    print(
        f"VERIFICATION PASSED: content_tables={checked_content_tables}, ext_hyperlinks={len(ext_hl_ids)}, "
        f"unique_ext_rels={len(set(ext_hl_ids))}, RIS={er_cnt}"
    )


def update_content_types(ct_bytes: bytes) -> bytes:
    ct_ns = "http://schemas.openxmlformats.org/package/2006/content-types"
    ET.register_namespace("", ct_ns)
    root = ET.fromstring(ct_bytes)
    for child in list(root):
        pn = child.attrib.get("PartName", "")
        if pn in ("/word/ink/ink1.xml", "/word/ink/ink2.xml"):
            root.remove(child)
    xml_decl = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\r\n'
    return (xml_decl + ET.tostring(root, encoding="unicode")).encode("utf-8")


def main() -> None:
    os.makedirs(DOCS_DIR, exist_ok=True)
    with open(IMG_3_1_PATH, "rb") as f:
        img31_bytes = f.read()
    with open(IMG_3_2_PATH, "rb") as f:
        img32_bytes = f.read()

    drop_media = {
        "word/ink/ink1.xml", "word/ink/ink2.xml",
        "word/media/image2.emf", "word/media/image3.emf",
        "word/media/image2.png", "word/media/image3.png",
    }

    with zipfile.ZipFile(TEMPLATE_PATH, "r") as zin:
        doc_bytes = zin.read("word/document.xml")
        set_bytes = zin.read("word/settings.xml")
        rels_bytes = zin.read("word/_rels/document.xml.rels")
        ct_bytes = zin.read("[Content_Types].xml")
        other_files = {
            name: zin.read(name)
            for name in zin.namelist()
            if name not in (
                "word/document.xml", "word/settings.xml", "word/_rels/document.xml.rels", "[Content_Types].xml"
            )
            and name not in drop_media
        }

    # Embed our custom Bab III diagrams into image4.png (rId22) & image5.png (rId23)
    other_files["word/media/image4.png"] = img31_bytes
    other_files["word/media/image5.png"] = img32_bytes

    xml_decl, orig_open = register_all_namespaces(doc_bytes)
    root = ET.fromstring(doc_bytes)
    body = root.find(wtag("body"))
    assert body is not None

    link_registry = HyperlinkRegistry(start_id=101)
    update_front_matter(body)

    tabel_2_1 = make_plain_tabel_2_1(ARTICLES_15, link_registry)
    tabel_2_2 = build_tabel_2_2()

    replace_chapter_sections(body, build_bab1_paragraphs(), "BAB I PENDAHULUAN", "BAB II TINJAUAN PUSTAKA")
    replace_chapter_sections(body, build_bab2_paragraphs(tabel_2_1, tabel_2_2), "BAB II TINJAUAN PUSTAKA", "BAB III METODE PENELITIAN")
    replace_chapter_sections(body, build_bab3_paragraphs(), "BAB III METODE PENELITIAN", "BAB IV HASIL YANG DIHARAPKAN")
    replace_chapter_sections(body, build_bab4_paragraphs(), "BAB IV HASIL YANG DIHARAPKAN", "DAFTAR PUSTAKA")
    replace_daftar_pustaka(body, link_registry)

    strip_all_last_rendered_page_breaks(root)

    out_doc_bytes = serialize_preserving_root(root, xml_decl, orig_open)
    out_set_bytes = enable_update_fields(set_bytes)
    out_rels_bytes = update_document_rels(rels_bytes, link_registry)
    out_ct_bytes = update_content_types(ct_bytes)

    with zipfile.ZipFile(OUTPUT_DOCX_PATH, "w", compression=zipfile.ZIP_DEFLATED) as zout:
        for name, data in other_files.items():
            zout.writestr(name, data)
        zout.writestr("[Content_Types].xml", out_ct_bytes)
        zout.writestr("word/document.xml", out_doc_bytes)
        zout.writestr("word/settings.xml", out_set_bytes)
        zout.writestr("word/_rels/document.xml.rels", out_rels_bytes)

    write_ris_file(OUTPUT_RIS_PATH)
    verify_outputs(OUTPUT_DOCX_PATH, OUTPUT_RIS_PATH)
    print(f"Wrote DOCX: {OUTPUT_DOCX_PATH}")
    print(f"Wrote RIS : {OUTPUT_RIS_PATH}")


if __name__ == "__main__":
    main()
