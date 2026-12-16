"""
Mesin data, pra-komputasi EDA, inferensi model asli (StandardScaler, MLP Tuned,
Logistic Regression), ekstraksi bobot jaringan saraf (7 -> 128 -> 64 -> 1), dan
pemrosesan batch CSV/Excel untuk antarmuka Bento RaisinScan.
"""

from __future__ import annotations

import base64
import io
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import streamlit as st

from mlp_network_viz import build_mlp_payload

BASE_DIR = Path(__file__).resolve().parent
MODELS_DIR = BASE_DIR / "models"
OUTPUTS_DIR = BASE_DIR / "outputs"
DATASET_PATH = BASE_DIR / "Dataset" / "Raisin_Dataset.xlsx"

FEATURES = [
    "Area",
    "MajorAxisLength",
    "MinorAxisLength",
    "Eccentricity",
    "ConvexArea",
    "Extent",
    "Perimeter",
]

FEATURE_META = [
    {"key": "Perimeter", "short": "Perimeter", "label": "Keliling Butir", "unit": "px", "step": 1.0, "decimals": 3},
    {"key": "Area", "short": "Area", "label": "Luas Piksel", "unit": "px²", "step": 100.0, "decimals": 0},
    {"key": "ConvexArea", "short": "ConvexArea", "label": "Luas Convex Hull", "unit": "px²", "step": 100.0, "decimals": 0},
    {"key": "MajorAxisLength", "short": "MajorAxis", "label": "Sumbu Utama", "unit": "px", "step": 1.0, "decimals": 3},
    {"key": "MinorAxisLength", "short": "MinorAxis", "label": "Sumbu Minor", "unit": "px", "step": 1.0, "decimals": 3},
    {"key": "Eccentricity", "short": "Eccentricity", "label": "Kelonjongan", "unit": "rasio", "step": 0.005, "decimals": 4},
    {"key": "Extent", "short": "Extent", "label": "Rasio Kotak", "unit": "rasio", "step": 0.005, "decimals": 4},
]

PRESETS = {
    "kecimen": {
        "name": "Kecimen Asli",
        "note": "Sampel representatif varietas Kecimen (ukuran ringkas & membulat)",
        "values": {
            "Area": 45928.0, "MajorAxisLength": 286.5406, "MinorAxisLength": 208.7600,
            "Eccentricity": 0.6850, "ConvexArea": 47336.0, "Extent": 0.6996, "Perimeter": 844.1620,
        },
    },
    "besni": {
        "name": "Besni Asli",
        "note": "Sampel representatif varietas Besni (butir besar & memanjang)",
        "values": {
            "Area": 137583.0, "MajorAxisLength": 649.5415, "MinorAxisLength": 273.2603,
            "Eccentricity": 0.9072, "ConvexArea": 142650.0, "Extent": 0.7316, "Perimeter": 1590.3540,
        },
    },
    "doubt345": {
        "name": "Kasus Ragu #345",
        "note": "Sampel nyata indeks 345 (aktual Kecimen, P(Besni) = 51,01% di zona tumpang tindih)",
        "values": {
            "Area": 75540.0, "MajorAxisLength": 422.0985, "MinorAxisLength": 237.6387,
            "Eccentricity": 0.8265, "ConvexArea": 78465.0, "Extent": 0.7051, "Perimeter": 1114.8800,
        },
    },
}


@st.cache_resource
def load_artifacts():
    scaler = joblib.load(MODELS_DIR / "scaler.joblib")
    mlp = joblib.load(MODELS_DIR / "mlp_best_model.joblib")
    logreg = joblib.load(MODELS_DIR / "logreg_baseline.joblib")
    voting_path = MODELS_DIR / "voting_model.joblib"
    stacking_path = MODELS_DIR / "stacking_model.joblib"
    voting = joblib.load(voting_path) if voting_path.exists() else None
    stacking = joblib.load(stacking_path) if stacking_path.exists() else None
    return scaler, mlp, logreg, voting, stacking


@st.cache_data
def load_static_bundle() -> dict:
    scaler, mlp, _, _, _ = load_artifacts()
    comparison_df = pd.read_csv(MODELS_DIR / "model_comparison.csv")
    ensemble_df = pd.read_csv(MODELS_DIR / "ensemble_comparison.csv")
    perm_df = pd.read_csv(MODELS_DIR / "permutation_importance.csv").sort_values("Peringkat")
    with open(MODELS_DIR / "evaluation_results.json", "r", encoding="utf-8") as f:
        eval_json = json.load(f)

    raw_df = pd.read_excel(DATASET_PATH)

    # 1. Ringkasan 5 model
    mlp_def = comparison_df[comparison_df["Model"] == "MLP (Default)"].iloc[0]
    models_list = []
    short_model_map = {
        "Logistic Regression (Baseline)": "Logistic Regression",
        "MLP Tuned (Best Model)": "MLP Tuned (128, 64)",
        "Soft Voting (MLP + LogReg)": "Soft Voting",
        "Stacking (MLP + LogReg + SVC)": "Stacking Ensemble",
    }
    for _, r in ensemble_df.iterrows():
        models_list.append({
            "name": short_model_map.get(r["Model"], r["Model"]),
            "cv_auc": round(float(r["5-Fold CV ROC-AUC"]), 4),
            "train_acc": round(float(r["Train Accuracy"]), 4),
            "test_acc": round(float(r["Test Accuracy"]), 4),
            "precision": round(float(r["Precision"]), 4),
            "recall": round(float(r["Recall"]), 4),
            "f1": round(float(r["F1-Score"]), 4),
            "roc_auc": round(float(r["ROC-AUC"]), 4),
        })
    models_list.insert(1, {
        "name": "MLP Default",
        "cv_auc": None,
        "train_acc": round(float(mlp_def["Train Accuracy"]), 4),
        "test_acc": round(float(mlp_def["Test Accuracy"]), 4),
        "precision": round(float(mlp_def["Precision"]), 4),
        "recall": round(float(mlp_def["Recall"]), 4),
        "f1": round(float(mlp_def["F1-Score"]), 4),
        "roc_auc": round(float(mlp_def["ROC-AUC"]), 4),
    })

    # 2. Permutation importance
    perm_list = [
        {
            "rank": int(r["Peringkat"]),
            "feature": str(r["Fitur Morfologi"]),
            "drop_auc": round(float(r["Mean Drop ROC-AUC"]), 4),
            "std_auc": round(float(r["Std ROC-AUC"]), 4),
            "drop_acc": round(float(r["Mean Drop Accuracy"]), 4),
        }
        for _, r in perm_df.iterrows()
    ]

    # 3. Rata-rata tiap kelas & histogram kapsul 12-bin untuk EDA interaktif
    means_by_cls = raw_df.groupby("Class")[FEATURES].mean()
    class_means = {
        "Kecimen": {f: float(means_by_cls.loc["Kecimen", f]) for f in FEATURES},
        "Besni": {f: float(means_by_cls.loc["Besni", f]) for f in FEATURES},
    }
    z_class_means = {
        cls: {
            f: round(float((class_means[cls][f] - scaler.mean_[i]) / scaler.scale_[i]), 4)
            for i, f in enumerate(FEATURES)
        }
        for cls in ["Kecimen", "Besni"]
    }

    eda_bins = {}
    for feat in FEATURES:
        vals_k = raw_df.loc[raw_df["Class"] == "Kecimen", feat].to_numpy()
        vals_b = raw_df.loc[raw_df["Class"] == "Besni", feat].to_numpy()
        lo, hi = float(raw_df[feat].min()), float(raw_df[feat].max())
        edges = np.linspace(lo, hi, 11)
        hk, _ = np.histogram(vals_k, bins=edges)
        hb, _ = np.histogram(vals_b, bins=edges)
        mk, mb = float(vals_k.mean()), float(vals_b.mean())
        pct = (mb - mk) / mk * 100.0
        eda_bins[feat] = {
            "mean_k": round(mk, 4),
            "mean_b": round(mb, 4),
            "pct_diff": round(pct, 1),
            "min": round(lo, 4),
            "max": round(hi, 4),
            "bins": [
                {
                    "label": f"{edges[i]:.2f}" if hi <= 2.0 else f"{edges[i]:,.0f}",
                    "k": int(hk[i]),
                    "b": int(hb[i]),
                }
                for i in range(len(hk))
            ],
        }

    # 4. Koordinat scatter 900 titik (Perimeter vs MajorAxisLength) untuk plot posisi sampel
    scatter_pts = [
        [
            round(float(r["Perimeter"]), 1),
            round(float(r["MajorAxisLength"]), 1),
            1 if r["Class"] == "Besni" else 0,
        ]
        for _, r in raw_df[["Perimeter", "MajorAxisLength", "Class"]].iterrows()
    ]

    # 5. Kurva konvergensi pelatihan asli (31 epoch)
    loss_curve = [round(float(x), 4) for x in getattr(mlp, "loss_curve_", [])]
    val_scores = [round(float(x), 4) for x in getattr(mlp, "validation_scores_", [])]

    # 6. Template CSV 10 sampel asli
    sample_10 = pd.concat(
        [raw_df[raw_df["Class"] == "Kecimen"].head(5), raw_df[raw_df["Class"] == "Besni"].head(5)],
        ignore_index=True,
    )[FEATURES + ["Class"]]
    template_csv = sample_10.to_csv(index=False)

    # 7. Gambar evaluasi laporan (base64 PNG) untuk galeri laporan resmi
    report_images = []
    fig_defs = [
        ("roc_curve_comparison.png", "Kurva ROC Data Uji", "LogReg 0,9590 vs MLP Tuned 0,9569 pada 180 sampel uji."),
        ("mlp_loss_curve.png", "Loss & Early Stopping", "Puncak validasi 86,11% di Epoch 10; berhenti otomatis di Epoch 31."),
        ("permutation_feature_importance.png", "Permutation Importance", "Perimeter mendominasi daya pisah (drop ROC-AUC 0,2650)."),
        ("ensemble_comparison.png", "Perbandingan Ensemble", "Soft Voting & Stacking setara dengan LogReg pada ambang 0,5."),
    ]
    for fname, title, cap in fig_defs:
        fpath = OUTPUTS_DIR / fname
        if fpath.exists():
            b64 = base64.b64encode(fpath.read_bytes()).decode("ascii")
            report_images.append({"title": title, "caption": cap, "src": f"data:image/png;base64,{b64}"})

    return {
        "features": FEATURES,
        "feature_meta": FEATURE_META,
        "presets": PRESETS,
        "eval_meta": {
            "train_size": int(eval_json["train_size"]),
            "test_size": int(eval_json["test_size"]),
            "random_state": int(eval_json["random_state"]),
            "best_params": eval_json["mlp_best_params"],
            "mlp_cv_auc": round(float(eval_json["mlp_best_cv_roc_auc"]), 4),
            "logreg_cv_auc": round(float(eval_json["logreg_cv_5fold_auc_mean"]), 4),
            "n_iter": int(eval_json["mlp_n_iter"]),
            "cm_mlp": eval_json["confusion_matrix_mlp_best"],
            "cm_logreg": eval_json["confusion_matrix_logreg"],
        },
        "models": models_list,
        "permutation": perm_list,
        "class_means": class_means,
        "z_class_means": z_class_means,
        "scaler_stats": {
            "mean": [round(float(x), 4) for x in scaler.mean_],
            "std": [round(float(x), 4) for x in scaler.scale_],
        },
        "eda_bins": eda_bins,
        "scatter_pts": scatter_pts,
        "convergence": {"loss": loss_curve, "val_acc": val_scores},
        "template_csv": template_csv,
        "report_images": report_images,
    }


def pick_random_sample(seed_counter: int) -> dict:
    raw_df = pd.read_excel(DATASET_PATH)
    rng = np.random.default_rng(42 + seed_counter * 17)
    idx = int(rng.integers(0, len(raw_df)))
    row = raw_df.iloc[idx]
    return {
        "row_index": idx,
        "actual_class": str(row["Class"]),
        "values": {f: round(float(row[f]), 4) for f in FEATURES},
    }


def compute_live_prediction(input_values: dict) -> dict:
    scaler, mlp, logreg, voting, stacking = load_artifacts()
    raw_vec = np.array([float(input_values.get(f, PRESETS["besni"]["values"][f])) for f in FEATURES], dtype=float)
    df_in = pd.DataFrame([dict(zip(FEATURES, raw_vec))], columns=FEATURES)
    scaled_df = pd.DataFrame(scaler.transform(df_in), columns=FEATURES)

    mlp_prob = mlp.predict_proba(scaled_df)[0]
    lr_prob = logreg.predict_proba(scaled_df)[0]

    p_k, p_b = float(mlp_prob[0]), float(mlp_prob[1])
    mlp_cls = int(p_b >= 0.5)
    lr_cls = int(float(lr_prob[1]) >= 0.5)

    def _pack_prob(prob_arr):
        cls_id = int(float(prob_arr[1]) >= 0.5)
        return {
            "pred_class": cls_id,
            "label": "Besni" if cls_id == 1 else "Kecimen",
            "p_kecimen": round(float(prob_arr[0]), 4),
            "p_besni": round(float(prob_arr[1]), 4),
            "confidence": round(float(max(prob_arr[0], prob_arr[1])), 4),
        }

    voting_info = _pack_prob(voting.predict_proba(scaled_df)[0]) if voting is not None else None
    stacking_info = _pack_prob(stacking.predict_proba(scaled_df)[0]) if stacking is not None else None

    z_vec = (raw_vec - scaler.mean_) / scaler.scale_
    in_doubt = 0.30 <= p_b <= 0.70

    return {
        "inputs": {f: round(float(raw_vec[i]), 4) for i, f in enumerate(FEATURES)},
        "z_scores": {f: round(float(z_vec[i]), 4) for i, f in enumerate(FEATURES)},
        "extreme_z": bool(np.any(np.abs(z_vec) > 3.0)),
        "mlp": {
            "pred_class": mlp_cls,
            "label": "Besni" if mlp_cls == 1 else "Kecimen",
            "p_kecimen": round(p_k, 4),
            "p_besni": round(p_b, 4),
            "confidence": round(max(p_k, p_b), 4),
            "in_doubt": in_doubt,
        },
        "logreg": _pack_prob(lr_prob),
        "voting": voting_info,
        "stacking": stacking_info,
        "agree": mlp_cls == lr_cls,
        "network": build_mlp_payload(raw_vec, FEATURES, scaler, mlp),
    }


def run_batch_prediction(filename: str, b64_content: str) -> dict:
    scaler, mlp, logreg, voting, stacking = load_artifacts()
    try:
        raw_bytes = base64.b64decode(b64_content)
        if filename.lower().endswith(".csv"):
            df = pd.read_csv(io.BytesIO(raw_bytes))
        elif filename.lower().endswith((".xlsx", ".xls")):
            df = pd.read_excel(io.BytesIO(raw_bytes))
        else:
            return {"ok": False, "error": "Format berkas harus .csv atau .xlsx."}
    except Exception as exc:
        return {"ok": False, "error": f"Gagal membaca berkas: {exc}"}

    missing = [c for c in FEATURES if c not in df.columns]
    if missing:
        return {"ok": False, "error": f"Kolom fitur wajib tidak ditemukan: {', '.join(missing)}."}

    num_df = df[FEATURES].apply(pd.to_numeric, errors="coerce")
    bad_mask = num_df.isnull().any(axis=1)
    if bad_mask.any():
        bad_idx = [str(i + 1) for i in df.index[bad_mask][:8]]
        return {
            "ok": False,
            "error": f"Terdapat {int(bad_mask.sum())} baris kosong/non-numerik (baris ke: {', '.join(bad_idx)}).",
        }

    scaled = pd.DataFrame(scaler.transform(num_df), columns=FEATURES)
    probs = mlp.predict_proba(scaled)
    preds = (probs[:, 1] >= 0.5).astype(int)

    out_df = df.copy()
    out_df["Prediksi_Kelas"] = preds
    out_df["Prediksi_Varietas"] = np.where(preds == 1, "Besni", "Kecimen")
    out_df["P_Kecimen"] = np.round(probs[:, 0], 4)
    out_df["P_Besni"] = np.round(probs[:, 1], 4)
    out_df["Zona_Ragu"] = (probs[:, 1] >= 0.30) & (probs[:, 1] <= 0.70)

    lr_probs = logreg.predict_proba(scaled)
    out_df["Prediksi_LogReg"] = np.where(lr_probs[:, 1] >= 0.5, "Besni", "Kecimen")
    out_df["P_Besni_LogReg"] = np.round(lr_probs[:, 1], 4)
    if voting is not None:
        v_probs = voting.predict_proba(scaled)
        out_df["Prediksi_Voting"] = np.where(v_probs[:, 1] >= 0.5, "Besni", "Kecimen")
        out_df["P_Besni_Voting"] = np.round(v_probs[:, 1], 4)
    if stacking is not None:
        s_probs = stacking.predict_proba(scaled)
        out_df["Prediksi_Stacking"] = np.where(s_probs[:, 1] >= 0.5, "Besni", "Kecimen")
        out_df["P_Besni_Stacking"] = np.round(s_probs[:, 1], 4)

    total = int(len(out_df))
    n_k = int((preds == 0).sum())
    n_b = total - n_k
    n_doubt = int(out_df["Zona_Ragu"].sum())

    accuracy_info = None
    if "Class" in out_df.columns:
        valid = out_df["Class"].isin(["Kecimen", "Besni"])
        if valid.any():
            correct = int((out_df.loc[valid, "Class"] == out_df.loc[valid, "Prediksi_Varietas"]).sum())
            n_val = int(valid.sum())
            accuracy_info = {"correct": correct, "total": n_val, "pct": round(correct / n_val * 100.0, 2)}

    preview_rows = []
    for idx, r in out_df.head(100).iterrows():
        preview_rows.append({
            "no": int(idx) + 1,
            "Perimeter": round(float(r["Perimeter"]), 2),
            "Area": round(float(r["Area"]), 0),
            "MajorAxis": round(float(r["MajorAxisLength"]), 2),
            "Eccentricity": round(float(r["Eccentricity"]), 4),
            "actual": str(r["Class"]) if "Class" in out_df.columns else None,
            "pred": str(r["Prediksi_Varietas"]),
            "p_besni": round(float(r["P_Besni"]), 4),
            "doubt": bool(r["Zona_Ragu"]),
        })

    return {
        "ok": True,
        "filename": filename,
        "total": total,
        "n_kecimen": n_k,
        "n_besni": n_b,
        "n_doubt": n_doubt,
        "accuracy": accuracy_info,
        "rows": preview_rows,
        "csv_out": out_df.to_csv(index=False),
    }
