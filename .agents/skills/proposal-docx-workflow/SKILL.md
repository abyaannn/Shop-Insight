---
name: proposal-docx-workflow
description: >-
  Use this skill when editing, rebuilding, or verifying the UMB TI 2026 Individual
  Proposal Penelitian (.docx/.ris), regenerating Bab III diagrams, or drafting
  the Group Capstone Project report and Sempro slides in Project_PHKM.
---

# Proposal & Capstone Report Workflow (`Project_PHKM`)

## Key Files
- Individual Proposal builder: `docs/scripts/build_proposal_docx.py`
- Bab III diagram generator: `docs/scripts/generate_bab3_diagrams.py`
- Official TI UMB 2026 templates & socialization notes: `docs/templates/`
  - `Template_Proposal_Penelitian_TI_2026.docx`
  - `Template_Capstone_Project_TI_2026.docx`
  - `PPT_Perubahan_Format_Pasca_Sempro_Capstone.pptx`
  - `catatan_sosialisasi_ti_umb_20261211.md`
- Active deliverables: `docs/Proposal_Penelitian_Lengkap_BAB1_BAB4_Abyan_41523010196.docx` and `docs/Referensi_Proposal_Abyan_APA7.ris`

## Steps for Updating the Individual Proposal
1. Keep all verified numbers synchronized with `data/dashboard_data.json` and `src/train_models.py` (`26.258` raw items, `20.848` unique orders, `1.980` recovered orders / `2.434` items, `32` PII columns removed, `970` panel rows `780/190`, `R² = 0,6471`, `MAE = 19,25`, `RMSE = 30,71`, `+13%` promo multiplier).
2. If modifying diagrams (`Gambar 3.1` or `Gambar 3.2`), edit `docs/scripts/generate_bab3_diagrams.py` and run inside sandbox:
   `MPLCONFIGDIR=/tmp/mpl_cache python3 docs/scripts/generate_bab3_diagrams.py`
3. Edit `docs/scripts/build_proposal_docx.py` while strictly enforcing Ibu Ida Farida's rules:
   - 1-to-1 symmetry between `1.2 Perumusan Masalah` and `1.3 Tujuan Penelitian` (4 items).
   - No "Kontribusi Individu" section inside the Individual Proposal.
   - Right-aligned equation numbers `(2.1)`–`(2.8)`.
   - Zero cell shading (`0` `<w:shd>`), zero floating tables (`0` `<w:tblpPr>`), upright non-italic table captions, and `0` em-dashes (`—`) in prose.
   - Timeline spans **Okt 2026 – Jan 2027** (`16` weeks, PHKM `7 Jan 2027`, Sempro tentative Jan 2027, zero mentions of Februari).
   - Minimum 15 verified journals (2022–2026) including UMB *Journal Collabits* (`https://publikasi.mercubuana.ac.id/index.php/collabits/article/view/37651`) in APA 7th style; verify any new link/DOI live before adding.
4. Rebuild and run verification:
   `python3 docs/scripts/build_proposal_docx.py`
5. Confirm `VERIFICATION PASSED: content_tables=6, ext_hyperlinks=35, unique_ext_rels=20, RIS=19` (or updated counts if intentionally changed) and check `/usr/bin/textutil -convert txt -stdout` for `0` em-dashes and clean XML formatting.

## Steps for Drafting the Group Capstone Report
1. Read `docs/templates/PPT_Perubahan_Format_Pasca_Sempro_Capstone.pptx` and inspect `docs/templates/Template_Capstone_Project_TI_2026.docx` before generating XML.
2. Combine all 3 team modules (Agung's Random Forest, Hisyam's K-Means, Abyan's XGBoost) into a single cohesive document following the new template (`1.5 Analisis Permasalahan`, `1.6 Skenario Pemanfaatan Produk`, combined Use Case, Boundary-Controller-Entity Sequence Diagrams, and `4.4.1–4.4.2` Alternatif Solusi & Solusi yang Dipilih).
3. Preserve backup files in `docs/` (`Laporan_Capstone_BAB1_BAB2_Abyan_41523010196*.docx` and `Proposal_Penelitian_BAB1_BAB2_*.docx`) untouched.
