---
name: xgboost-pipeline-eval
description: >-
  Use this skill when running, auditing, or debugging src/train_models.py,
  verifying anti-data-leakage and Zero-PII compliance on Dataset_PHKM, inspecting
  single-model XGBoost metrics, or synchronizing data/dashboard_data.json for Laravel.
---

# XGBoost Pipeline & Data Audit (`Project_PHKM`)

## Scope Rules
- Single-model focus for Sempro & PHKM: `XGBRegressor` with `log1p` target and `max(0, expm1(pred))` inverse transform (`src/train_models.py`).
- Do **not** add multi-algorithm benchmark experiments for Sempro/PHKM; multi-model comparison is reserved for future Skripsi/TA work.
- Source dataset is `../Dataset_PHKM` (`Indonesia E-Commerce Sales & Shipping 2023–2025`, 24 months: Dec 2023 – Nov 2025). Never use `indonesia_umkm_ecommerce_consumer_behavior_enriched_2026.csv` (verified synthetic).

## Steps
1. Verify environment and execute training pipeline using the project venv:
   `.venv/bin/python src/train_models.py`
2. Audit **Zero-PII & Raw Data Hygiene**:
   - Confirm `32` extra columns in Sept 2024 raw files (containing PII such as recipient name, phone, username, address) are excluded from clean outputs and `data/dashboard_data.json`.
   - Confirm date recovery (`1.980` unique orders / `2.434` item rows across Dec 2024 and Jul 2025) uses `Waktu Pesanan Dibuat` and never fabricates timestamps.
3. Audit **Anti-Data-Leakage (Time Series)**:
   - Confirm all lag (`1, 2, 3, 4, 8`) and rolling features (`roll_4, roll_8, std_4`) apply `.shift(1)` prior to rolling aggregation.
   - Confirm train/test split is strictly chronological (`quantile(0.8)` cutoff → `780` train, `190` test) with zero row shuffling.
4. Inspect `data/dashboard_data.json` after execution:
   - Check `overview` (`26.258` raw items, `20.848` orders, `17.768` completed, `2.830` cancelled / `13.57%`, `44.783` units).
   - Check `forecast.metrics` (`r2`, `mae`, `rmse`), `forecast.feature_importance`, per-category `test_mae`/`test_rmse`, and `future_4w` forecasts.
   - Verify restock derivation (`safety stock` `5%–40%`, double-date promo multiplier `+13%` from `59.5` normal vs `113.04` promo daily units).
5. Confirm `data/dashboard_data.json` matches Laravel's expected JSON contract (and update reports/docs if any metric changed intentionally).
