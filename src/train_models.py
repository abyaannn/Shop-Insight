"""
Pipeline Pelatihan Model Lokal — PHKM 2027 & Capstone Project
Program Studi Teknik Informatika, Universitas Mercu Buana

Tim Pengembang:
- Agung Ramadany (41523010197)         : Klasifikasi Risiko Pembatalan (Random Forest)
- Hisam Abdullah (41523010201)        : Segmentasi Profil Transaksi (K-Means)
- Abyan Daffi Apriansyah (41523010196) : Prediksi Penjualan Mingguan (XGBoost)

Cara menjalankan di terminal VS Code:
    python src/train_models.py
"""

import argparse
import glob
import json
import os
import zipfile
import joblib
import numpy as np
import pandas as pd
from imblearn.over_sampling import SMOTE
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.ensemble import GradientBoostingRegressor, RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    davies_bouldin_score,
    f1_score,
    mean_absolute_error,
    mean_squared_error,
    precision_score,
    r2_score,
    recall_score,
    roc_auc_score,
    silhouette_score,
)
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.preprocessing import StandardScaler

try:
    from xgboost import XGBRegressor
    HAS_XGBOOST = True
except ImportError:
    HAS_XGBOOST = False

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
SIBLING_DATASET_DIR = os.path.join(os.path.dirname(BASE_DIR), "Dataset_PHKM")
MODELS_DIR = os.path.join(BASE_DIR, "models")
WEB_DIR = os.path.join(BASE_DIR, "web_static")
ZIP_PATH = os.path.join(DATA_DIR, "archive.zip")
EXTRACT_DIR = os.path.join(DATA_DIR, "extracted")

os.makedirs(MODELS_DIR, exist_ok=True)


def _is_valid_data_file(path: str) -> bool:
    name = os.path.basename(path)
    return not name.startswith("._") and not name.startswith("~$") and "__MACOSX" not in path


def locate_dataset(dataset_dir: str | None = None):
    if os.path.exists(ZIP_PATH) and not os.path.exists(EXTRACT_DIR):
        print(f"[INFO] Mengekstrak {ZIP_PATH} ...")
        with zipfile.ZipFile(ZIP_PATH, "r") as z:
            z.extractall(EXTRACT_DIR)

    search_roots = []
    for candidate in (dataset_dir, os.environ.get("PHKM_DATASET_DIR"), DATA_DIR, SIBLING_DATASET_DIR):
        if candidate and os.path.isdir(candidate) and candidate not in search_roots:
            search_roots.append(candidate)

    for root in search_roots:
        clean_candidates = sorted(
            f for f in glob.glob(os.path.join(root, "**", "all_months_clean.csv"), recursive=True)
            if _is_valid_data_file(f)
        )
        raw_candidates = sorted(
            f for f in glob.glob(os.path.join(root, "**", "*_public.xlsx"), recursive=True)
            if _is_valid_data_file(f)
        )
        if clean_candidates and raw_candidates:
            return clean_candidates[0], raw_candidates

    searched = ", ".join(search_roots) if search_roots else DATA_DIR
    raise FileNotFoundError(
        f"Dataset tidak ditemukan di [{searched}]! Pastikan 'all_months_clean.csv' dan file '*_public.xlsx' "
        "tersedia di folder 'Dataset_PHKM' atau 'data/' (atau gunakan --dataset-dir)."
    )


def main():
    parser = argparse.ArgumentParser(description="Melatih ulang 3 model PHKM 2027 (RF, K-Means, XGBoost).")
    parser.add_argument(
        "--dataset-dir",
        default=None,
        help="Path folder dataset (default: otomatis cari di ./data lalu ../Dataset_PHKM).",
    )
    args = parser.parse_args()

    print("=" * 65)
    print("MELATIH ULANG 3 MODEL PHKM 2027 (RF + K-MEANS + XGBOOST)")
    print("=" * 65)

    clean_csv, raw_files = locate_dataset(args.dataset_dir)
    print(f"[1/5] Membaca data bersih: {clean_csv}")
    df_clean = pd.read_csv(clean_csv, sep=";", encoding="utf-8-sig")

    print(f"[2/5] Membaca {len(raw_files)} file RAW_PUBLIC & membersihkan anomali ...")
    # Catatan audit:
    # - File SeptemberSales2024_public.xlsx memuat 32 kolom data pribadi -> langsung dibuang
    #   dengan hanya memilih 5 kolom standar non-PII.
    # - File DecemberSales2024 & JulySales2025 kosong pada 'Waktu Pesanan Dibuat' -> dipulihkan
    #   lewat kolom 'Waktu Pengiriman Diatur'.
    dfs = []
    for f in raw_files:
        tmp = pd.read_excel(f)
        if "Waktu Pesanan Dibuat" in tmp.columns:
            dt = pd.to_datetime(tmp["Waktu Pesanan Dibuat"], errors="coerce")
            if "Waktu Pengiriman Diatur" in tmp.columns:
                dt = dt.fillna(pd.to_datetime(tmp["Waktu Pengiriman Diatur"], errors="coerce"))
        else:
            dt = pd.to_datetime(tmp["Waktu Pengiriman Diatur"], errors="coerce")
        tmp["order_dt"] = dt
        dfs.append(tmp[["order_id", "product_category", "Status Pesanan", "Jumlah", "order_dt"]])

    raw_all = pd.concat(dfs, ignore_index=True)
    valid = raw_all[(raw_all["Status Pesanan"] != "Batal") & (raw_all["order_dt"].notnull())].copy()
    valid["date"] = valid["order_dt"].dt.floor("D")
    valid["ym"] = valid["order_dt"].dt.to_period("M").astype(str)

    order_dates = raw_all.groupby("order_id")["order_dt"].first()
    df_clean["order_dt"] = df_clean["order_id"].map(order_dates)

    # ---- OVERVIEW ----
    m_agg = valid.groupby("ym").agg(orders=("order_id", "nunique"), qty=("Jumlah", "sum")).reset_index()
    df_done = df_clean[df_clean["Status Pesanan"] == "Selesai"].copy()
    df_done["ym"] = df_done["order_dt"].dt.to_period("M").astype(str)
    m_rev = df_done.groupby("ym")["Total Pembayaran"].sum().reindex(m_agg["ym"], fill_value=0).values
    m_agg["rev_jt"] = np.round(m_rev / 1e6, 2)
    top8_df = valid.groupby("product_category")["Jumlah"].sum().sort_values(ascending=False).head(8)

    full_idx = pd.date_range(valid["date"].min(), valid["date"].max(), freq="D")
    d_ord = valid.groupby("date")["order_id"].nunique().reindex(full_idx, fill_value=0)
    d_qty = valid.groupby("date")["Jumlah"].sum().reindex(full_idx, fill_value=0)
    is_dbl = full_idx.day == full_idx.month

    overview = {
        "total_raw_items": int(len(raw_all)),
        "total_orders": int(df_clean["order_id"].nunique()),
        "active_items": int(len(valid)),
        "total_units_sold": int(valid["Jumlah"].sum()),
        "completed_orders": int((df_clean["Status Pesanan"] == "Selesai").sum()),
        "cancelled_orders": int((df_clean["Status Pesanan"] == "Batal").sum()),
        "cancel_rate_pct": round(float((df_clean["Status Pesanan"] == "Batal").mean() * 100), 2),
        "total_categories": int(raw_all["product_category"].nunique()),
        "recovered_dates": int(df_clean["Waktu Pesanan Dibuat"].isnull().sum()),
        "total_revenue_completed_idr": int(df_done["Total Pembayaran"].sum()),
        "monthly": {
            "months": m_agg["ym"].tolist(),
            "orders": [int(x) for x in m_agg["orders"]],
            "qty": [int(x) for x in m_agg["qty"]],
            "rev_jt": [float(x) for x in m_agg["rev_jt"]],
        },
        "top8": {
            "labels": top8_df.index.tolist(),
            "values": [int(x) for x in top8_df.values],
        },
        "promo": {
            "regular_orders": round(float(d_ord[~is_dbl].mean()), 2),
            "double_orders": round(float(d_ord[is_dbl].mean()), 2),
            "regular_qty": round(float(d_qty[~is_dbl].mean()), 2),
            "double_qty": round(float(d_qty[is_dbl].mean()), 2),
            "multiplier": round(float(d_ord[is_dbl].mean() / d_ord[~is_dbl].mean()), 2),
        },
    }

    # ---- MODEL 1 (AGUNG): RANDOM FOREST (62 FITUR PRA-CHECKOUT) ----
    print("[3/5] Melatih Modul 1 — Random Forest (Agung Ramadany) ...")
    df_rf = df_clean.copy()
    df_rf["is_cancelled"] = (df_rf["Status Pesanan"] == "Batal").astype(int)

    for c in ["total_qty", "total_weight_gr", "Total Diskon", "num_product_categories", "Perkiraan Ongkos Kirim"]:
        df_rf[c] = pd.to_numeric(df_rf[c], errors="coerce").fillna(0)

    df_rf["avg_weight_per_item"] = df_rf["total_weight_gr"] / df_rf["total_qty"].replace(0, 1)
    df_rf["est_shipping_per_qty"] = df_rf["Perkiraan Ongkos Kirim"] / df_rf["total_qty"].replace(0, 1)

    dt_rf = pd.to_datetime(df_rf["Waktu Pesanan Dibuat"], errors="coerce")
    df_rf["is_missing_time"] = dt_rf.isnull().astype(int)
    df_rf["order_hour"] = dt_rf.dt.hour.fillna(-1)
    df_rf["order_dayofweek"] = dt_rf.dt.dayofweek.fillna(-1)
    df_rf["is_weekend"] = dt_rf.dt.dayofweek.isin([5, 6]).astype(int)

    df_rf["primary_category"] = df_rf["product_categories"].astype(str).apply(lambda x: x.split(",")[0].strip())
    top_cats_rf = df_rf["primary_category"].value_counts().nlargest(15).index
    df_rf["primary_category_grp"] = df_rf["primary_category"].where(df_rf["primary_category"].isin(top_cats_rf), "Other")

    top_ship_rf = df_rf["Opsi Pengiriman"].value_counts().nlargest(10).index
    df_rf["opsi_pengiriman_grp"] = df_rf["Opsi Pengiriman"].where(df_rf["Opsi Pengiriman"].isin(top_ship_rf), "Other")

    top_prov_rf = df_rf["Provinsi"].value_counts().nlargest(12).index
    df_rf["provinsi_grp"] = df_rf["Provinsi"].where(df_rf["Provinsi"].isin(top_prov_rf), "Other")

    num_features_rf = [
        "total_qty", "total_weight_gr", "Total Diskon", "num_product_categories",
        "Perkiraan Ongkos Kirim", "avg_weight_per_item", "est_shipping_per_qty",
        "is_missing_time", "order_hour", "order_dayofweek", "is_weekend",
    ]
    cat_features_rf = ["Metode Pembayaran", "opsi_pengiriman_grp", "provinsi_grp", "primary_category_grp"]

    X_rf_df = pd.get_dummies(df_rf[num_features_rf + cat_features_rf], columns=cat_features_rf, drop_first=False)
    y_rf = df_rf["is_cancelled"].values

    X_tr, X_te, y_tr, y_te = train_test_split(
        X_rf_df, y_rf, test_size=0.20, random_state=42, stratify=y_rf
    )
    X_tr_sm, y_tr_sm = SMOTE(random_state=42).fit_resample(X_tr, y_tr)

    rf_models = {
        "RF Baseline": RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1),
        "RF + SMOTE": RandomForestClassifier(n_estimators=200, random_state=42, n_jobs=-1),
        "RF Tuned + Balanced": RandomForestClassifier(
            n_estimators=300, max_depth=14, min_samples_leaf=5,
            class_weight="balanced", random_state=42, n_jobs=-1,
        ),
    }
    rf_models["RF Baseline"].fit(X_tr, y_tr)
    rf_models["RF + SMOTE"].fit(X_tr_sm, y_tr_sm)
    rf_models["RF Tuned + Balanced"].fit(X_tr, y_tr)

    scenarios_rf = []
    for name, clf in rf_models.items():
        yp = clf.predict(X_te)
        ypr = clf.predict_proba(X_te)[:, 1]
        scenarios_rf.append({
            "model": name,
            "accuracy": round(accuracy_score(y_te, yp) * 100, 2),
            "precision": round(precision_score(y_te, yp) * 100, 2),
            "recall": round(recall_score(y_te, yp) * 100, 2),
            "f1": round(f1_score(y_te, yp) * 100, 2),
            "roc_auc": round(roc_auc_score(y_te, ypr), 4),
            "cm": confusion_matrix(y_te, yp).tolist(),
            "n_train": int(len(y_tr_sm) if name == "RF + SMOTE" else len(y_tr)),
            "n_test": int(len(y_te)),
        })

    rf_best = rf_models["RF Tuned + Balanced"]
    yp_f = rf_best.predict(X_te)
    ypr_f = rf_best.predict_proba(X_te)[:, 1]

    skf_rf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    cv_auc_rf = cross_val_score(rf_best, X_tr, y_tr, cv=skf_rf, scoring="roc_auc", n_jobs=-1)

    joblib.dump(
        {"model": rf_best, "columns": list(X_rf_df.columns)},
        os.path.join(MODELS_DIR, "rf_model.joblib"),
    )

    rf_port = RandomForestClassifier(
        n_estimators=15, max_depth=6, class_weight="balanced", random_state=42, n_jobs=-1
    )
    rf_port.fit(X_tr, y_tr)
    yp_p = rf_port.predict(X_te)
    ypr_p = rf_port.predict_proba(X_te)[:, 1]

    trees_json = []
    for est in rf_port.estimators_:
        t = est.tree_
        probs = [round(float(t.value[i][0][1] / t.value[i][0].sum()), 4) for i in range(t.node_count)]
        trees_json.append({
            "f": [int(x) for x in t.feature],
            "t": [round(float(x), 4) for x in t.threshold],
            "l": [int(x) for x in t.children_left],
            "r": [int(x) for x in t.children_right],
            "p": probs,
        })

    imp_series = pd.Series(rf_best.feature_importances_, index=X_rf_df.columns).sort_values(ascending=False).head(12)
    rf_top12_imp = [
        {"name": str(col), "val": round(float(val) * 100, 2), "score": round(float(val), 4)}
        for col, val in imp_series.items()
    ]

    pay_options = [str(x) for x in df_rf["Metode Pembayaran"].value_counts().index.tolist()]
    ship_options = [str(x) for x in top_ship_rf]
    if "Other" in df_rf["opsi_pengiriman_grp"].values and "Other" not in ship_options:
        ship_options.append("Other")
    prov_options = [str(x) for x in top_prov_rf]
    if "Other" in df_rf["provinsi_grp"].values and "Other" not in prov_options:
        prov_options.append("Other")
    primary_cat_options = [str(x) for x in top_cats_rf]
    if "Other" in df_rf["primary_category_grp"].values and "Other" not in primary_cat_options:
        primary_cat_options.append("Other")

    pay_rates = df_rf.groupby("Metode Pembayaran").agg(
        total=("is_cancelled", "count"),
        cancelled=("is_cancelled", "sum"),
        rate=("is_cancelled", lambda x: round(float(x.mean()) * 100, 2)),
    ).sort_values("rate", ascending=False).reset_index().to_dict("records")
    ship_rates = df_rf.groupby("opsi_pengiriman_grp").agg(
        total=("is_cancelled", "count"),
        cancelled=("is_cancelled", "sum"),
        rate=("is_cancelled", lambda x: round(float(x.mean()) * 100, 2)),
    ).sort_values("rate", ascending=False).reset_index().to_dict("records")

    rf_section = {
        "n_features": int(X_rf_df.shape[1]),
        "metrics_benchmark": {
            "model_name": "RF Tuned + Balanced",
            "accuracy": round(accuracy_score(y_te, yp_f) * 100, 2),
            "precision": round(precision_score(y_te, yp_f) * 100, 2),
            "recall": round(recall_score(y_te, yp_f) * 100, 2),
            "f1": round(f1_score(y_te, yp_f) * 100, 2),
            "roc_auc": round(roc_auc_score(y_te, ypr_f), 4),
            "cv_roc_auc_mean": round(float(cv_auc_rf.mean()), 4),
            "cv_roc_auc_std": round(float(cv_auc_rf.std()), 4),
            "cm": confusion_matrix(y_te, yp_f).tolist(),
            "n_train": int(len(y_tr)),
            "n_train_smote": int(len(y_tr_sm)),
            "n_test": int(len(y_te)),
        },
        "scenarios": scenarios_rf,
        "metrics_portable": {
            "accuracy": round(accuracy_score(y_te, yp_p) * 100, 2),
            "precision": round(precision_score(y_te, yp_p) * 100, 2),
            "recall": round(recall_score(y_te, yp_p) * 100, 2),
            "f1": round(f1_score(y_te, yp_p) * 100, 2),
            "roc_auc": round(roc_auc_score(y_te, ypr_p), 4),
            "n_trees": 15,
            "max_depth": 6,
        },
        "feature_schema": {
            "columns": list(X_rf_df.columns),
            "num": num_features_rf,
            "pay": pay_options,
            "ship": ship_options,
            "prov": prov_options,
            "primary_cat": primary_cat_options,
        },
        "feature_importance": rf_top12_imp,
        "pay_rates": pay_rates,
        "ship_rates": ship_rates,
        "trees": trees_json,
    }
    print(
        f"      -> RF Tuned+Balanced AUC={rf_section['metrics_benchmark']['roc_auc']}, "
        f"Acc={rf_section['metrics_benchmark']['accuracy']}%, "
        f"Recall={rf_section['metrics_benchmark']['recall']}%, "
        f"CV={rf_section['metrics_benchmark']['cv_roc_auc_mean']}±{rf_section['metrics_benchmark']['cv_roc_auc_std']}"
    )

    # ---- MODEL 2 (HISYAM): K-MEANS (K=4 + CAPPING P99 + LOG1P + SCALER + PCA) ----
    print("[4/5] Melatih Modul 2 — K-Means Clustering (Hisam Abdullah) ...")
    df_km = df_clean.drop(columns=["order_dt"], errors="ignore").drop_duplicates().copy()
    df_km = df_km[df_km["Status Pesanan"] == "Selesai"]
    df_km = df_km[
        (df_km["Total Pembayaran"] > 0)
        & (df_km["total_qty"] > 0)
        & (df_km["total_weight_gr"] > 0)
        & (df_km["total_returned_qty"] == 0)
    ].copy()
    df_km["avg_price_per_item"] = df_km["Total Pembayaran"] / df_km["total_qty"]

    km_cols = [
        "total_qty",
        "total_weight_gr",
        "num_product_categories",
        "Total Pembayaran",
        "avg_price_per_item",
    ]
    df_km_model = df_km[km_cols].copy()
    cap_limits = {}
    for col in km_cols:
        upper_limit = float(df_km_model[col].quantile(0.99))
        cap_limits[col] = round(upper_limit, 4)
        df_km_model[col] = np.clip(df_km_model[col], a_min=0, a_max=upper_limit)

    df_km_log = np.log1p(df_km_model)
    scaler = StandardScaler()
    X_km_scaled = scaler.fit_transform(df_km_log)

    eval_k, eval_wcss, eval_sil, eval_dbi = [], [], [], []
    for k in range(2, 11):
        km = KMeans(n_clusters=k, init="k-means++", n_init=10, random_state=42)
        lbls = km.fit_predict(X_km_scaled)
        eval_k.append(k)
        eval_wcss.append(round(float(km.inertia_), 2))
        eval_sil.append(round(float(silhouette_score(X_km_scaled, lbls)), 4))
        eval_dbi.append(round(float(davies_bouldin_score(X_km_scaled, lbls)), 4))

    km4 = KMeans(n_clusters=4, init="k-means++", n_init=10, random_state=42)
    df_km["Cluster"] = km4.fit_predict(X_km_scaled)

    pca = PCA(n_components=2, random_state=42)
    pca_coords = pca.fit_transform(X_km_scaled)
    df_km["pc1"] = pca_coords[:, 0]
    df_km["pc2"] = pca_coords[:, 1]
    pca_centroids = pca.transform(km4.cluster_centers_)

    joblib.dump(
        {
            "scaler": scaler,
            "kmeans": km4,
            "pca": pca,
            "cols": km_cols,
            "cap_limits": cap_limits,
        },
        os.path.join(MODELS_DIR, "kmeans_model.joblib"),
    )

    names_km = [
        "Eceran Ringan (Reguler)",
        "Keranjang Campuran (Multi-Kategori)",
        "Pembelian Grosir Ekonomis",
        "Transaksi Bernilai Tinggi (Premium)",
    ]
    strat_km = [
        "Optimalkan voucher minimum belanja rendah (Rp30rb–Rp50rb) dan penawaran add-on item murah di checkout untuk meningkatkan nilai keranjang (upselling).",
        "Tawarkan paket bundling lintas kategori serta subsidi ongkir hemat/kargo untuk mendorong pembelian beragam SKU dalam satu pesanan.",
        "Berikan harga grosir bertingkat (tier pricing) dan diskon kuantitas pada satu kategori utama untuk menjaga repeat order pelanggan stok.",
        "Prioritaskan pengemasan ekstra aman, opsi pengiriman terproteksi, serta konfirmasi stok cepat untuk mempertahankan loyalitas pembeli bernilai tinggi.",
    ]
    km_profiles = []
    for c in range(4):
        sub = df_km[df_km["Cluster"] == c]
        km_profiles.append({
            "id": c,
            "name": names_km[c],
            "strategy": strat_km[c],
            "count": int(len(sub)),
            "pct": round(len(sub) / len(df_km) * 100, 2),
            "mean_qty": round(float(sub["total_qty"].mean()), 2),
            "med_qty": int(sub["total_qty"].median()),
            "mean_wt": round(float(sub["total_weight_gr"].mean()), 2),
            "mean_cats": round(float(sub["num_product_categories"].mean()), 2),
            "mean_pay": round(float(sub["Total Pembayaran"].mean()), 2),
            "med_pay": int(round(float(sub["Total Pembayaran"].median()))),
            "mean_avg_price": round(float(sub["avg_price_per_item"].mean()), 2),
            "top_payment": str(sub["Metode Pembayaran"].value_counts().index[0]),
            "top_province": str(sub["Provinsi"].value_counts().index[0]),
        })

    scatter_pts = []
    for c in range(4):
        for _, r in df_km[df_km["Cluster"] == c].sample(n=50, random_state=42).iterrows():
            scatter_pts.append({
                "pay_k": round(float(r["Total Pembayaran"]) / 1000, 1),
                "wt_kg": round(float(r["total_weight_gr"]) / 1000, 2),
                "qty": int(r["total_qty"]),
                "cats": int(r["num_product_categories"]),
                "avg_price_k": round(float(r["avg_price_per_item"]) / 1000, 1),
                "pc1": round(float(r["pc1"]), 4),
                "pc2": round(float(r["pc2"]), 4),
                "cluster": c,
            })

    idx_k4 = eval_k.index(4)
    kmeans_section = {
        "n_samples": int(len(df_km)),
        "k_optimal": 4,
        "features": km_cols,
        "silhouette_k4": eval_sil[idx_k4],
        "dbi_k4": eval_dbi[idx_k4],
        "cap_limits": cap_limits,
        "scaler_mean": [round(float(v), 5) for v in scaler.mean_],
        "scaler_std": [round(float(v), 5) for v in scaler.scale_],
        "centroids": [[round(float(v), 5) for v in row] for row in km4.cluster_centers_],
        "pca_components": [[round(float(v), 6) for v in row] for row in pca.components_],
        "pca_mean": [round(float(v), 6) for v in pca.mean_],
        "pca_explained_var": [round(float(v), 4) for v in pca.explained_variance_ratio_],
        "pca_centroids": [[round(float(v), 4) for v in row] for row in pca_centroids],
        "eval_k": eval_k,
        "eval_wcss": eval_wcss,
        "eval_sil": eval_sil,
        "eval_dbi": eval_dbi,
        "profiles": km_profiles,
        "scatter": scatter_pts,
    }
    print(
        f"      -> K-Means K=4 n={kmeans_section['n_samples']}, "
        f"Silhouette={kmeans_section['silhouette_k4']}, DBI={kmeans_section['dbi_k4']}"
    )

    # ---- MODEL 3 (ABYAN): XGBOOST / GRADIENT BOOSTING ----
    engine_label = "XGBRegressor (XGBoost)" if HAS_XGBOOST else "GradientBoostingRegressor (Scikit-Learn)"
    print(f"[5/5] Melatih Modul 3 — Prediksi Mingguan ({engine_label}) — Abyan Daffi Apriansyah ...")
    top10_cats = valid.groupby("product_category")["Jumlah"].sum().nlargest(10).index.tolist()
    full_weeks = pd.date_range(valid["date"].min(), valid["date"].max(), freq="W")
    panel_rows, cat_weekly_series = [], {}
    for cat_idx, cat in enumerate(top10_cats):
        s = valid[valid["product_category"] == cat].groupby("date")["Jumlah"].sum().resample("W").sum().reindex(full_weeks, fill_value=0)
        cat_weekly_series[cat] = s
        df_c = s.to_frame(name="y")
        df_c["cat_id"] = cat_idx
        df_c["cat_name"] = cat
        df_c["month"] = df_c.index.month
        df_c["week"] = df_c.index.isocalendar().week.astype(int)
        for l in [1, 2, 3, 4, 8]:
            df_c[f"lag_{l}"] = df_c["y"].shift(l)
        df_c["roll_4"] = df_c["y"].shift(1).rolling(4).mean()
        df_c["roll_8"] = df_c["y"].shift(1).rolling(8).mean()
        df_c["std_4"] = df_c["y"].shift(1).rolling(4).std()
        df_c["date_idx"] = df_c.index
        panel_rows.append(df_c.dropna())

    panel = pd.concat(panel_rows, ignore_index=True).sort_values("date_idx")
    cutoff = panel["date_idx"].quantile(0.8)
    tr = panel[panel["date_idx"] <= cutoff]
    te = panel[panel["date_idx"] > cutoff].copy()
    feat_cols = ["cat_id", "month", "week", "lag_1", "lag_2", "lag_3", "lag_4", "lag_8", "roll_4", "roll_8", "std_4"]

    def make_reg():
        if HAS_XGBOOST:
            return XGBRegressor(
                n_estimators=150, max_depth=3, learning_rate=0.05,
                subsample=0.85, colsample_bytree=0.85, reg_alpha=0.5, reg_lambda=1.5,
                random_state=42, objective="reg:squarederror"
            )
        return GradientBoostingRegressor(random_state=42, max_depth=3, n_estimators=100, learning_rate=0.05)

    reg = make_reg()
    reg.fit(tr[feat_cols], np.log1p(tr["y"]))
    te["pred"] = np.maximum(0, np.expm1(reg.predict(te[feat_cols])))

    reg_full = make_reg()
    reg_full.fit(panel[feat_cols], np.log1p(panel["y"]))
    joblib.dump({"model": reg_full, "feat_cols": feat_cols, "categories": top10_cats}, os.path.join(MODELS_DIR, "forecast_model.joblib"))

    test_dates = [d.strftime("%Y-%m-%d") for d in sorted(te["date_idx"].unique())]
    future_dates = [(full_weeks[-1] + pd.Timedelta(weeks=w)).strftime("%Y-%m-%d") for w in range(1, 5)]

    gb_name_map = {
        "roll_8": "Rolling Mean 8 Minggu", "lag_1": "Lag 1 Minggu Lalu",
        "std_4": "Volatilitas (Std 4 Mgg)", "roll_4": "Rolling Mean 4 Minggu",
        "cat_id": "Kategori Produk", "lag_2": "Lag 2 Minggu Lalu",
        "lag_4": "Lag 4 Minggu Lalu", "lag_8": "Lag 8 Minggu Lalu",
    }
    gb_imps = sorted([
        {"name": gb_name_map.get(k, k), "val": round(float(v) * 100, 1)}
        for k, v in zip(feat_cols, reg.feature_importances_)
    ], key=lambda x: x["val"], reverse=True)[:6]

    categories_fc = {}
    for cat_idx, cat in enumerate(top10_cats):
        sub_te = te[te["cat_name"] == cat].sort_values("date_idx")
        ya = [int(v) for v in sub_te["y"].values]
        yp = [round(float(v), 1) for v in sub_te["pred"].values]
        hist = list(cat_weekly_series[cat].values.astype(float))
        fut = []
        for w in range(1, 5):
            fdt = full_weeks[-1] + pd.Timedelta(weeks=w)
            rf_row = pd.DataFrame([{
                "cat_id": cat_idx, "month": fdt.month, "week": int(fdt.isocalendar().week),
                "lag_1": hist[-1], "lag_2": hist[-2], "lag_3": hist[-3], "lag_4": hist[-4], "lag_8": hist[-8],
                "roll_4": float(np.mean(hist[-4:])), "roll_8": float(np.mean(hist[-8:])),
                "std_4": float(np.std(hist[-4:], ddof=1)),
            }])
            pn = max(0.0, float(np.expm1(reg_full.predict(rf_row)[0])))
            fut.append(round(pn, 1))
            hist.append(pn)
        categories_fc[cat] = {
            "total_24m": int(cat_weekly_series[cat].sum()),
            "avg_week": round(float(cat_weekly_series[cat].mean()), 1),
            "test_mae": round(float(mean_absolute_error(ya, yp)), 1),
            "test_rmse": round(float(np.sqrt(mean_squared_error(ya, yp))), 1),
            "actual": ya, "pred": yp, "future_4w": fut,
        }

    forecast_section = {
        "model_note": f"Model Aktif: {engine_label} (Transformasi log1p)",
        "metrics": {
            "r2": round(float(r2_score(te["y"], te["pred"])), 4),
            "mae": round(float(mean_absolute_error(te["y"], te["pred"])), 2),
            "rmse": round(float(np.sqrt(mean_squared_error(te["y"], te["pred"]))), 2),
            "n_train": int(len(tr)),
            "n_test": int(len(te)),
        },
        "test_dates": test_dates,
        "future_dates": future_dates,
        "feature_importance": gb_imps,
        "categories": categories_fc,
    }
    print(f"      -> Forecast R2={forecast_section['metrics']['r2']}, MAE={forecast_section['metrics']['mae']}")

    dashboard_data = {
        "meta": {
            "brand_name": "Shop Insight",
            "title": "Shop Insight — PHKM 2027",
            "subtitle": "Pengembangan Model Data Science untuk Analisis Perilaku dan Prediksi Aktivitas Konsumen pada Platform E-Commerce",
            "institution": "Program Studi Teknik Informatika — Fakultas Ilmu Komputer — Universitas Mercu Buana",
            "lecturer": "Sabar Rudiarto, M.Kom.",
            "dataset_name": "Indonesia E-Commerce Sales & Shipping 2023–2025 (Kaggle)",
            "period": "1 Desember 2023 – 30 November 2025 (24 Bulan)",
            "team": [
                {"name": "Agung Ramadany", "nim": "41523010197", "module": "Klasifikasi Risiko Pembatalan", "algo": "Random Forest (Tuned + Balanced, 62 Fitur Pra-Checkout)"},
                {"name": "Hisam Abdullah", "nim": "41523010201", "module": "Segmentasi Profil Transaksi", "algo": "K-Means Clustering (K=4, Capping P99 + log1p + StandardScaler + PCA)"},
                {"name": "Abyan Daffi Apriansyah", "nim": "41523010196", "module": "Prediksi Penjualan Mingguan", "algo": engine_label},
            ],
        },
        "overview": overview,
        "rf": rf_section,
        "kmeans": kmeans_section,
        "forecast": forecast_section,
    }

    out_json = os.path.join(DATA_DIR, "dashboard_data.json")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(dashboard_data, f, ensure_ascii=False, indent=2)

    out_js = os.path.join(WEB_DIR, "data.js")
    with open(out_js, "w", encoding="utf-8") as f:
        f.write("// Auto-generated by src/train_models.py\nwindow.PHKM_DATA = ")
        json.dump(dashboard_data, f, ensure_ascii=False)
        f.write(";\n")

    print("=" * 65)
    print(f"SELESAI! Model tersimpan di '{MODELS_DIR}' dan data di '{out_json}'.")
    print("Jalankan dashboard dengan: streamlit run app.py")
    print("=" * 65)


if __name__ == "__main__":
    main()
