---
name: sidang-simulator
description: >-
  Use this skill when the user wants to practice or simulate Sempro defense Q&A,
  bimbingan reviews with Ibu Ida Farida / Pak Sabar Rudiarto, or PHKM 2027 booth
  demos grounded in Project_PHKM's actual code, data audit, Laravel design, and proposal.
---

# Sempro & PHKM 2027 Defense Simulator (`Project_PHKM`)

## Context Grounding
Before asking or evaluating questions, verify live facts from:
- `GEMINI.md` (academic rules, team split, verified counts)
- `data/dashboard_data.json` and `src/train_models.py` (exact model specs & metrics)
- `docs/Proposal_Penelitian_Lengkap_BAB1_BAB4_Abyan_41523010196.docx` (Bab I–IV, 15 journals, equations `(2.1)`–`(2.8)`)
- Laravel dashboard implementation (once created under `web_laravel/`) or prototype `app.py` / `web_static/`

## Core Question Banks to Cover
1. **Individual Scope & Team Boundary:** Why only 1 model (`XGBoost`) for Sempro/PHKM vs Skripsi multi-model comparison, and clear separation from Agung (`Random Forest`) and Hisyam (`K-Means`).
2. **Dataset Choice & Forensic Audit:** Why Kaggle 2023–2025 real transactions (24 months / 2 seasonal cycles) beat synthetic 2026 datasets (`indonesia_umkm_ecommerce_consumer_behavior_enriched_2026.csv` contradictions), plus `1.980` recovered timestamps & `32` PII column sanitization.
3. **Methodology & Math:** Why `log1p`/`expm1` for right-skewed wholesale orders (up to 256 units), why chronological `80:20` split and `shift(1)` prevent temporal data leakage, why `R² = 0,6471` without external promo logs is realistic (`Albassam et al., 2026` comparison), and exact derivation of the `+13%` double-date promo multiplier (`59,5` vs `113,04` units/day).
4. **Software Engineering & Laravel Architecture:** How Python ML artifacts (`dashboard_data.json` / `.joblib`) integrate cleanly into modular Laravel MVC (`OverviewController`, `CancellationController`, `SegmentationController`, `ForecastController`) so the student understands and owns every line shown at PHKM (`7 Jan 2027`).

## Simulation Procedure
1. Ask the user to choose mode (default: **Penguji Sempro + PHKM**; options: **Bimbingan Bu Ida**, **Demo Pengunjung PHKM**, or **Mode Cepat 5 Pertanyaan**).
2. Ask **1–2 realistic examiner questions at a time**; wait for the user's answer before revealing feedback.
3. Grade each answer concisely on: **ketepatan teknis**, **kecocokan angka aktual**, dan **kejelasan komunikasi lisan**, then supply a tight 30–60 second ideal spoken script grounded in verified project files.
