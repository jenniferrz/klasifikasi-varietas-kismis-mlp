import json
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

# Konfigurasi halaman
st.set_page_config(
    page_title="Klasifikasi Varietas Kismis — Kelompok Melati",
    page_icon="🍇",
    layout="wide",
)

# Path relatif dari root workspace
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

FEATURE_HELP = {
    "Area": "Luas area piksel di dalam batas butir kismis (rentang data: 25.387 – 235.047).",
    "MajorAxisLength": "Panjang sumbu utama elips kismis (rentang data: 225,63 – 997,29).",
    "MinorAxisLength": "Panjang sumbu minor elips kismis (rentang data: 143,71 – 492,28).",
    "Eccentricity": "Kelonjongan elips kismis, 0–1 (rentang data: 0,3487 – 0,9621).",
    "ConvexArea": "Luas poligon cembung terkecil / convex hull (rentang data: 26.139 – 278.217).",
    "Extent": "Rasio luas kismis terhadap kotak pembatas (rentang data: 0,3799 – 0,8355).",
    "Perimeter": "Panjang keliling batas luar butir kismis (rentang data: 619,07 – 2.697,75).",
}

# Sampel nyata representatif dari Dataset/Raisin_Dataset.xlsx
PRESET_KECIMEN = {
    "Area": 45928.0,
    "MajorAxisLength": 286.5406,
    "MinorAxisLength": 208.7600,
    "Eccentricity": 0.6850,
    "ConvexArea": 47336.0,
    "Extent": 0.6996,
    "Perimeter": 844.1620,
}

PRESET_BESNI = {
    "Area": 137583.0,
    "MajorAxisLength": 649.5415,
    "MinorAxisLength": 273.2603,
    "Eccentricity": 0.9072,
    "ConvexArea": 142650.0,
    "Extent": 0.7316,
    "Perimeter": 1590.3540,
}

DEFAULT_INPUT = {
    "Area": 78902.0,
    "MajorAxisLength": 407.8040,
    "MinorAxisLength": 247.8484,
    "Eccentricity": 0.7988,
    "ConvexArea": 81651.0,
    "Extent": 0.7074,
    "Perimeter": 1119.5090,
}


@st.cache_resource
def load_artifacts():
    """Memuat scaler dan model terlatih dari folder models/."""
    scaler = joblib.load(MODELS_DIR / "scaler.joblib")
    mlp_model = joblib.load(MODELS_DIR / "mlp_best_model.joblib")
    logreg_model = joblib.load(MODELS_DIR / "logreg_baseline.joblib")
    return scaler, mlp_model, logreg_model


@st.cache_data
def load_evaluation_data():
    """Memuat metrik evaluasi, permutation importance, dan template contoh."""
    comparison_df = pd.read_csv(MODELS_DIR / "model_comparison.csv")
    perm_df = pd.read_csv(MODELS_DIR / "permutation_importance.csv")
    with open(MODELS_DIR / "evaluation_results.json", "r", encoding="utf-8") as f:
        eval_json = json.load(f)

    template_csv = b""
    if DATASET_PATH.exists():
        raw_df = pd.read_excel(DATASET_PATH)
        sample_df = pd.concat(
            [
                raw_df[raw_df["Class"] == "Kecimen"].head(5),
                raw_df[raw_df["Class"] == "Besni"].head(5),
            ],
            ignore_index=True,
        )[FEATURES]
        template_csv = sample_df.to_csv(index=False).encode("utf-8")

    return comparison_df, perm_df, eval_json, template_csv


def set_input_preset(values: dict):
    """Callback untuk mengisi nilai preset ke st.session_state."""
    for feat, val in values.items():
        st.session_state[f"input_{feat}"] = float(val)


def init_session_state():
    """Inisialisasi default input di session_state."""
    for feat, val in DEFAULT_INPUT.items():
        key = f"input_{feat}"
        if key not in st.session_state:
            st.session_state[key] = float(val)


def predict_dataframe(df_features: pd.DataFrame, scaler, model):
    """Melakukan penskalaan dan prediksi pada DataFrame 7 fitur."""
    scaled = pd.DataFrame(scaler.transform(df_features[FEATURES]), columns=FEATURES)
    preds = model.predict(scaled)
    probs = model.predict_proba(scaled)
    return preds, probs


# Inisialisasi state dan muat artefak
init_session_state()
scaler, mlp_model, logreg_model = load_artifacts()
comparison_df, perm_df, eval_json, template_csv = load_evaluation_data()

# Sidebar informasi ringkas proyek
with st.sidebar:
    st.header("ℹ️ Informasi Proyek")
    st.markdown(
        """
        **Kelompok:** Kelompok Melati  
        **Studi Kasus:** Klasifikasi Varietas Kismis (*Kecimen* vs *Besni*)  
        **Dataset:** *Raisin Dataset* (900 sampel, 7 fitur morfologi)  
        **Model Utama:** MLP Tuned `(128, 64)`, aktivasi `tanh`, `alpha=0.001`  
        **Baseline:** Logistic Regression  
        **Reproducibility:** `RANDOM_STATE = 42`
        """
    )
    st.divider()
    st.caption("Pemetaan Kelas Target:")
    st.code("0 -> Kecimen\n1 -> Besni", language="text")

# Judul Utama
st.title("🍇 Klasifikasi Varietas Kismis (Kecimen vs Besni) — Kelompok Melati")
st.markdown(
    "Aplikasi interaktif untuk memprediksi varietas kismis berdasarkan **7 fitur morfologi** "
    "menggunakan model ***Multilayer Perceptron* (MLP)** terlatih serta membandingkannya dengan *baseline* ***Logistic Regression***."
)

tab1, tab2, tab3 = st.tabs(
    [
        "🔍 Prediksi Satuan (Demo Interaktif)",
        "📂 Prediksi Massal (Batch CSV / Excel)",
        "📊 Performa & Interpretasi Model",
    ]
)

# ==============================================================================
# TAB 1: PREDIKSI SATUAN
# ==============================================================================
with tab1:
    st.subheader("Demo Prediksi Satuan")
    st.write("Gunakan tombol *preset* untuk mengisi contoh sampel nyata dari dataset, atau masukkan nilai fitur secara manual.")

    col_p1, col_p2, col_p3, _ = st.columns([1.3, 1.3, 1.0, 3.0])
    with col_p1:
        st.button(
            "🟢 Isi Contoh Kecimen",
            on_click=set_input_preset,
            args=(PRESET_KECIMEN,),
            use_container_width=True,
        )
    with col_p2:
        st.button(
            "🟠 Isi Contoh Besni",
            on_click=set_input_preset,
            args=(PRESET_BESNI,),
            use_container_width=True,
        )
    with col_p3:
        st.button(
            "🔄 Reset",
            on_click=set_input_preset,
            args=(DEFAULT_INPUT,),
            use_container_width=True,
        )

    st.markdown("---")
    c1, c2, c3 = st.columns(3)
    with c1:
        area = st.number_input("Area", min_value=0.0, format="%.4f", key="input_Area", help=FEATURE_HELP["Area"])
        major_axis = st.number_input("MajorAxisLength", min_value=0.0, format="%.4f", key="input_MajorAxisLength", help=FEATURE_HELP["MajorAxisLength"])
        minor_axis = st.number_input("MinorAxisLength", min_value=0.0, format="%.4f", key="input_MinorAxisLength", help=FEATURE_HELP["MinorAxisLength"])
    with c2:
        eccentricity = st.number_input("Eccentricity", min_value=0.0, max_value=1.0, format="%.4f", key="input_Eccentricity", help=FEATURE_HELP["Eccentricity"])
        convex_area = st.number_input("ConvexArea", min_value=0.0, format="%.4f", key="input_ConvexArea", help=FEATURE_HELP["ConvexArea"])
    with c3:
        extent = st.number_input("Extent", min_value=0.0, max_value=1.0, format="%.4f", key="input_Extent", help=FEATURE_HELP["Extent"])
        perimeter = st.number_input("Perimeter", min_value=0.0, format="%.4f", key="input_Perimeter", help=FEATURE_HELP["Perimeter"])

    if st.button("🚀 Prediksi Varietas", type="primary"):
        input_df = pd.DataFrame(
            [
                {
                    "Area": area,
                    "MajorAxisLength": major_axis,
                    "MinorAxisLength": minor_axis,
                    "Eccentricity": eccentricity,
                    "ConvexArea": convex_area,
                    "Extent": extent,
                    "Perimeter": perimeter,
                }
            ]
        )

        mlp_pred, mlp_prob = predict_dataframe(input_df, scaler, mlp_model)
        lr_pred, lr_prob = predict_dataframe(input_df, scaler, logreg_model)

        label_map = {0: "Kecimen", 1: "Besni"}
        mlp_label = label_map[int(mlp_pred[0])]
        lr_label = label_map[int(lr_pred[0])]

        prob_kecimen = float(mlp_prob[0][0])
        prob_besni = float(mlp_prob[0][1])

        st.markdown("### Hasil Prediksi")
        res_col1, res_col2 = st.columns([1.4, 1.0])

        with res_col1:
            with st.container(border=True):
                st.markdown("#### 🧠 Model Utama: MLP Tuned")
                if mlp_label == "Kecimen":
                    st.success(f"**Prediksi Varietas: {mlp_label} (Kelas 0)**")
                else:
                    st.warning(f"**Prediksi Varietas: {mlp_label} (Kelas 1)**")

                m1, m2 = st.columns(2)
                m1.metric("Probabilitas Kecimen (0)", f"{prob_kecimen * 100:.2f}%")
                m2.metric("Probabilitas Besni (1)", f"{prob_besni * 100:.2f}%")

                st.caption("Tingkat Keyakinan (*Confidence*) Kecimen (0):")
                st.progress(prob_kecimen)
                st.caption("Tingkat Keyakinan (*Confidence*) Besni (1):")
                st.progress(prob_besni)

        with res_col2:
            with st.container(border=True):
                st.markdown("#### 📏 Pembanding: Logistic Regression")
                lr_conf = float(lr_prob[0][int(lr_pred[0])])
                st.info(f"**Prediksi Baseline: {lr_label} (Kelas {int(lr_pred[0])})**")
                st.metric("Keyakinan Model Baseline", f"{lr_conf * 100:.2f}%")
                if mlp_label == lr_label:
                    st.caption("✅ Kedua model sepakat pada prediksi varietas ini.")
                else:
                    st.caption("⚠️ Terdapat perbedaan prediksi antara MLP Tuned dan Logistic Regression.")

# ==============================================================================
# TAB 2: PREDIKSI MASSAL (BATCH)
# ==============================================================================
with tab2:
    st.subheader("Prediksi Massal (Batch CSV / Excel)")
    st.write("Unggah file `.csv` atau `.xlsx` yang memuat 7 kolom fitur morfologi kismis untuk diprediksi secara massal menggunakan **MLP Tuned**.")

    if template_csv:
        st.download_button(
            label="📥 Download Template CSV Contoh (10 Sampel)",
            data=template_csv,
            file_name="template_raisin_10_samples.csv",
            mime="text/csv",
        )

    uploaded_file = st.file_uploader("Pilih file CSV atau Excel", type=["csv", "xlsx"])

    if uploaded_file is not None:
        try:
            if uploaded_file.name.lower().endswith(".csv"):
                batch_df = pd.read_csv(uploaded_file)
            else:
                batch_df = pd.read_excel(uploaded_file)

            missing_cols = [col for col in FEATURES if col not in batch_df.columns]
            if missing_cols:
                st.error(f"Kolom wajib tidak ditemukan: {', '.join(missing_cols)}. Pastikan file memiliki 7 kolom fitur: {', '.join(FEATURES)}.")
            elif batch_df[FEATURES].isnull().any().any():
                st.error("Terdapat nilai kosong (NaN) pada kolom fitur. Harap lengkapi data sebelum prediksi.")
            else:
                preds, probs = predict_dataframe(batch_df, scaler, mlp_model)
                result_df = batch_df.copy()
                result_df["Prediksi_Kelas"] = preds
                result_df["Prediksi_Varietas"] = result_df["Prediksi_Kelas"].map({0: "Kecimen", 1: "Besni"})
                result_df["Probabilitas_Kecimen"] = probs[:, 0].round(4)
                result_df["Probabilitas_Besni"] = probs[:, 1].round(4)

                total_rows = len(result_df)
                n_kecimen = int((preds == 0).sum())
                n_besni = int((preds == 1).sum())

                s1, s2, s3 = st.columns(3)
                s1.metric("Total Sampel Diprediksi", total_rows)
                s2.metric("Prediksi Kecimen (0)", f"{n_kecimen} ({n_kecimen / total_rows * 100:.1f}%)")
                s3.metric("Prediksi Besni (1)", f"{n_besni} ({n_besni / total_rows * 100:.1f}%)")

                st.markdown("#### Pratinjau Hasil Prediksi")
                st.dataframe(result_df, use_container_width=True)

                out_csv = result_df.to_csv(index=False).encode("utf-8")
                st.download_button(
                    label="💾 Download Hasil Prediksi (.csv)",
                    data=out_csv,
                    file_name="hasil_prediksi_kismis_mlp.csv",
                    mime="text/csv",
                    type="primary",
                )
        except Exception as exc:
            st.error(f"Gagal memproses file: {exc}")

# ==============================================================================
# TAB 3: PERFORMA & INTERPRETASI MODEL
# ==============================================================================
with tab3:
    st.subheader("Performa & Interpretasi Model")

    best_params = eval_json.get("mlp_best_params", {})
    p1, p2, p3, p4 = st.columns(4)
    p1.metric("Arsitektur Terbaik", str(tuple(best_params.get("hidden_layer_sizes", []))))
    p2.metric("Fungsi Aktivasi", str(best_params.get("activation", "-")))
    p3.metric("Regularisasi (alpha)", str(best_params.get("alpha", "-")))
    p4.metric("5-Fold CV ROC-AUC", f"{eval_json.get('mlp_best_cv_roc_auc', 0):.4f}")

    st.markdown("#### Tabel Perbandingan Metrik pada Data Uji (180 Sampel)")
    st.dataframe(comparison_df, use_container_width=True, hide_index=True)

    st.markdown("#### Peringkat *Permutation Feature Importance* (MLP Tuned)")
    st.dataframe(perm_df, use_container_width=True, hide_index=True)

    st.markdown("#### Visualisasi Evaluasi dan Analisis Lanjutan")
    g1, g2 = st.columns(2)
    with g1:
        st.image(str(OUTPUTS_DIR / "confusion_matrix_comparison.png"), caption="1. Confusion Matrix: Logistic Regression vs MLP Tuned", use_container_width=True)
        st.image(str(OUTPUTS_DIR / "mlp_loss_curve.png"), caption="3. Kurva Loss & Early Stopping MLP Terbaik", use_container_width=True)
    with g2:
        st.image(str(OUTPUTS_DIR / "roc_curve_comparison.png"), caption="2. Perbandingan Kurva ROC pada Data Uji", use_container_width=True)
        st.image(str(OUTPUTS_DIR / "permutation_feature_importance.png"), caption="4. Permutation Feature Importance (ROC-AUC & Accuracy Drop)", use_container_width=True)
