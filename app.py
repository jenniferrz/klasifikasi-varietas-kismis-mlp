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
    initial_sidebar_state="expanded",
)

# Custom CSS untuk tampilan modern, elegan, dan bersih
st.markdown(
    """
    <style>
    /* Sembunyikan menu & footer bawaan Streamlit */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}

    /* Latar belakang utama & tipografi */
    .stApp {
        background-color: #FAF8FA;
        color: #1F2421;
    }

    .block-container {
        padding-top: 1.5rem;
        padding-bottom: 2.5rem;
        max-width: 1240px;
    }

    /* Hero Banner */
    .hero-banner {
        background: linear-gradient(135deg, #6B2D5C 0%, #4E1F43 60%, #8A5233 100%);
        padding: 1.75rem 2rem;
        border-radius: 16px;
        color: #FFFFFF;
        box-shadow: 0 8px 24px rgba(107, 45, 92, 0.16);
        margin-bottom: 1.5rem;
        border: 1px solid rgba(255, 255, 255, 0.12);
    }
    .hero-title {
        font-size: 1.85rem;
        font-weight: 700;
        margin: 0 0 0.45rem 0;
        letter-spacing: -0.02em;
        color: #FFFFFF;
    }
    .hero-subtitle {
        font-size: 0.98rem;
        color: rgba(255, 255, 255, 0.90);
        margin: 0 0 1rem 0;
        line-height: 1.5;
    }
    .hero-badges {
        display: flex;
        flex-wrap: wrap;
        gap: 0.5rem;
    }
    .hero-badge {
        background: rgba(255, 255, 255, 0.15);
        border: 1px solid rgba(255, 255, 255, 0.25);
        color: #FFFFFF;
        padding: 0.28rem 0.75rem;
        border-radius: 999px;
        font-size: 0.80rem;
        font-weight: 600;
        backdrop-filter: blur(4px);
    }
    .hero-badge-gold {
        background: rgba(200, 138, 54, 0.28);
        border: 1px solid rgba(235, 179, 98, 0.55);
        color: #FFF4E0;
    }

    /* Sidebar Info Cards */
    .sidebar-card {
        background-color: #FFFFFF;
        border: 1px solid #E8DCE5;
        border-radius: 12px;
        padding: 0.75rem 0.9rem;
        margin-bottom: 0.65rem;
        box-shadow: 0 2px 6px rgba(31, 36, 33, 0.04);
    }
    .sidebar-card-label {
        font-size: 0.75rem;
        font-weight: 600;
        color: #6B2D5C;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        margin-bottom: 0.2rem;
    }
    .sidebar-card-value {
        font-size: 0.90rem;
        font-weight: 500;
        color: #1F2421;
        line-height: 1.35;
    }

    /* Target Class Pill Badges */
    .pill-row {
        display: flex;
        gap: 0.5rem;
        flex-wrap: wrap;
        margin-top: 0.35rem;
    }
    .pill-kecimen {
        background-color: #E6F2EA;
        color: #245C38;
        border: 1px solid #B7DEC5;
        padding: 0.32rem 0.75rem;
        border-radius: 999px;
        font-size: 0.82rem;
        font-weight: 600;
    }
    .pill-besni {
        background-color: #FDF1DF;
        color: #8E5410;
        border: 1px solid #ECCB96;
        padding: 0.32rem 0.75rem;
        border-radius: 999px;
        font-size: 0.82rem;
        font-weight: 600;
    }

    /* Styling Kontainer & Kartu */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background-color: #FFFFFF;
        border-radius: 12px !important;
        border: 1px solid #E7DCE4 !important;
        box-shadow: 0 3px 12px rgba(31, 36, 33, 0.04);
    }

    /* Styling Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0.5rem;
        background-color: #F2ECF1;
        padding: 0.35rem;
        border-radius: 12px;
        margin-bottom: 1rem;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 9px;
        padding: 0.55rem 1.1rem;
        font-weight: 600;
        color: #4A3D47;
    }
    .stTabs [aria-selected="true"] {
        background-color: #FFFFFF !important;
        color: #6B2D5C !important;
        box-shadow: 0 2px 6px rgba(107, 45, 92, 0.12);
    }

    /* Styling Tombol */
    .stButton > button {
        border-radius: 10px;
        font-weight: 600;
        transition: all 0.2s ease;
    }
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #6B2D5C 0%, #863873 100%);
        border: none;
        color: #FFFFFF;
        padding: 0.65rem 1.25rem;
        box-shadow: 0 4px 12px rgba(107, 45, 92, 0.24);
    }
    .stButton > button[kind="primary"]:hover {
        box-shadow: 0 6px 16px rgba(107, 45, 92, 0.32);
        transform: translateY(-1px);
    }
    .stButton > button[kind="secondary"] {
        background-color: #FFFFFF;
        border: 1px solid #D9C8D5;
        color: #3D2838;
    }
    .stButton > button[kind="secondary"]:hover {
        border-color: #6B2D5C;
        color: #6B2D5C;
        background-color: #FAF4F8;
    }

    /* Kartu Hasil Prediksi */
    .result-badge {
        display: inline-block;
        padding: 0.45rem 1rem;
        border-radius: 999px;
        font-size: 1.05rem;
        font-weight: 700;
        margin: 0.35rem 0 0.85rem 0;
    }
    .badge-kecimen {
        background-color: #E6F2EA;
        color: #1F5B35;
        border: 1px solid #A8D7B8;
    }
    .badge-besni {
        background-color: #FDF1DF;
        color: #8D510B;
        border: 1px solid #E9C182;
    }
    .big-conf {
        font-size: 2.15rem;
        font-weight: 800;
        color: #6B2D5C;
        line-height: 1.1;
        margin-bottom: 0.25rem;
    }
    .conf-caption {
        font-size: 0.85rem;
        color: #5A625E;
        margin-bottom: 0.9rem;
    }

    /* Metric Summary Cards untuk Batch & Tab 3 */
    .soft-metric-card {
        background: #FFFFFF;
        border: 1px solid #E7DCE4;
        border-left: 4px solid #6B2D5C;
        border-radius: 12px;
        padding: 0.9rem 1.1rem;
        box-shadow: 0 2px 8px rgba(31, 36, 33, 0.04);
    }
    .soft-metric-card.amber {
        border-left-color: #C88A36;
    }
    .soft-metric-card.sage {
        border-left-color: #3B7A57;
    }
    .soft-metric-label {
        font-size: 0.80rem;
        font-weight: 600;
        color: #5C6360;
        margin-bottom: 0.25rem;
    }
    .soft-metric-val {
        font-size: 1.45rem;
        font-weight: 700;
        color: #1F2421;
    }

    /* Step Guide Badges Tab 2 */
    .step-pill {
        display: inline-block;
        background-color: #F3EBF1;
        color: #6B2D5C;
        font-weight: 700;
        font-size: 0.78rem;
        padding: 0.2rem 0.65rem;
        border-radius: 999px;
        margin-bottom: 0.45rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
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
    "Eccentricity": "Tingkat kelonjongan elips kismis, bernilai 0–1 (rentang data: 0,3487 – 0,9621).",
    "ConvexArea": "Luas poligon cembung terkecil / convex hull (rentang data: 26.139 – 278.217).",
    "Extent": "Rasio luas area kismis terhadap kotak pembatasnya (rentang data: 0,3799 – 0,8355).",
    "Perimeter": "Panjang keliling batas luar butir kismis dalam piksel (rentang data: 619,07 – 2.697,75).",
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
    """Memuat scaler dan model terlatih dari folder models/ (termasuk ensemble opsional)."""
    scaler = joblib.load(MODELS_DIR / "scaler.joblib")
    mlp_model = joblib.load(MODELS_DIR / "mlp_best_model.joblib")
    logreg_model = joblib.load(MODELS_DIR / "logreg_baseline.joblib")

    voting_path = MODELS_DIR / "voting_model.joblib"
    stacking_path = MODELS_DIR / "stacking_model.joblib"
    voting_model = joblib.load(voting_path) if voting_path.exists() else None
    stacking_model = joblib.load(stacking_path) if stacking_path.exists() else None
    return scaler, mlp_model, logreg_model, voting_model, stacking_model


@st.cache_data
def load_evaluation_data():
    """Memuat metrik evaluasi, komparasi ensemble, permutation importance, dan template contoh."""
    comparison_df = pd.read_csv(MODELS_DIR / "model_comparison.csv")
    ensemble_path = MODELS_DIR / "ensemble_comparison.csv"
    ensemble_df = pd.read_csv(ensemble_path) if ensemble_path.exists() else comparison_df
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

    return comparison_df, ensemble_df, perm_df, eval_json, template_csv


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
scaler, mlp_model, logreg_model, voting_model, stacking_model = load_artifacts()
comparison_df, ensemble_df, perm_df, eval_json, template_csv = load_evaluation_data()

# ==============================================================================
# SIDEBAR TERSTRUKTUR
# ==============================================================================
with st.sidebar:
    st.markdown("### 🍇 Informasi Proyek")
    st.markdown(
        """
        <div class="sidebar-card">
            <div class="sidebar-card-label">👥 Kelompok</div>
            <div class="sidebar-card-value">Kelompok Melati (PjBL Machine Learning)</div>
        </div>
        <div class="sidebar-card">
            <div class="sidebar-card-label">📊 Dataset</div>
            <div class="sidebar-card-value">Raisin Dataset — 900 sampel (450 Kecimen, 450 Besni) &amp; 7 fitur morfologi</div>
        </div>
        <div class="sidebar-card">
            <div class="sidebar-card-label">🧠 Model Utama</div>
            <div class="sidebar-card-value">MLP Tuned <code>(128, 64)</code>, aktivasi <code>tanh</code>, <code>alpha=0.001</code></div>
        </div>
        <div class="sidebar-card">
            <div class="sidebar-card-label">📏 Model Pembanding</div>
            <div class="sidebar-card-value">Logistic Regression (Baseline Linear)</div>
        </div>
        <div class="sidebar-card">
            <div class="sidebar-card-label">🔁 Reproducibility</div>
            <div class="sidebar-card-value"><code>RANDOM_STATE = 42</code> &amp; <code>StandardScaler</code></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("#### 🏷️ Pemetaan Kelas Target")
    st.markdown(
        """
        <div class="pill-row">
            <span class="pill-kecimen">0 → Kecimen</span>
            <span class="pill-besni">1 → Besni</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

# ==============================================================================
# HERO HEADER BANNER
# ==============================================================================
st.markdown(
    """
    <div class="hero-banner">
        <div class="hero-title">🍇 Klasifikasi Varietas Kismis (Kecimen vs Besni)</div>
        <div class="hero-subtitle">
            Sistem klasifikasi berbasis fitur morfologi kuantitatif menggunakan algoritma
            <strong>Multilayer Perceptron (MLP)</strong> terlatih dan pembanding <strong>Logistic Regression</strong>.
        </div>
        <div class="hero-badges">
            <span class="hero-badge">👥 Kelompok Melati</span>
            <span class="hero-badge hero-badge-gold">🧠 MLP Tuned (128, 64) · Tanh</span>
            <span class="hero-badge">📦 Raisin Dataset · 900 Sampel</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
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
    with st.container(border=True):
        st.markdown("#### ⚡ Kontrol Cepat (*Preset* Sampel Nyata)")
        st.caption("Pilih contoh sampel asli dari dataset untuk mengisi otomatis 7 fitur morfologi, atau ubah nilainya secara manual di bawah.")
        col_p1, col_p2, col_p3, _ = st.columns([1.3, 1.3, 1.0, 2.4])
        with col_p1:
            st.button(
                "🟢 Isi Contoh Kecimen",
                on_click=set_input_preset,
                args=(PRESET_KECIMEN,),
                width="stretch",
            )
        with col_p2:
            st.button(
                "🟠 Isi Contoh Besni",
                on_click=set_input_preset,
                args=(PRESET_BESNI,),
                width="stretch",
            )
        with col_p3:
            st.button(
                "🔄 Reset",
                on_click=set_input_preset,
                args=(DEFAULT_INPUT,),
                width="stretch",
            )

    col_dim, col_shape = st.columns([1.35, 1.0])
    with col_dim:
        with st.container(border=True):
            st.markdown("#### 📐 Dimensi Ukuran Butir Kismis")
            d1, d2 = st.columns(2)
            with d1:
                area = st.number_input("Area (px²)", min_value=0.0, format="%.4f", key="input_Area", help=FEATURE_HELP["Area"])
                major_axis = st.number_input("MajorAxisLength (px)", min_value=0.0, format="%.4f", key="input_MajorAxisLength", help=FEATURE_HELP["MajorAxisLength"])
                perimeter = st.number_input("Perimeter (px)", min_value=0.0, format="%.4f", key="input_Perimeter", help=FEATURE_HELP["Perimeter"])
            with d2:
                convex_area = st.number_input("ConvexArea (px²)", min_value=0.0, format="%.4f", key="input_ConvexArea", help=FEATURE_HELP["ConvexArea"])
                minor_axis = st.number_input("MinorAxisLength (px)", min_value=0.0, format="%.4f", key="input_MinorAxisLength", help=FEATURE_HELP["MinorAxisLength"])

    with col_shape:
        with st.container(border=True):
            st.markdown("#### 🧬 Bentuk & Proporsi Geometri")
            eccentricity = st.number_input("Eccentricity (0–1)", min_value=0.0, max_value=1.0, format="%.4f", key="input_Eccentricity", help=FEATURE_HELP["Eccentricity"])
            extent = st.number_input("Extent (0–1)", min_value=0.0, max_value=1.0, format="%.4f", key="input_Extent", help=FEATURE_HELP["Extent"])
            st.info("💡 **Tips:** `Perimeter` dan `ConvexArea` merupakan dua fitur paling berpengaruh dalam membedakan varietas *Kecimen* dan *Besni*.")

    predict_clicked = st.button("🚀 Prediksi Varietas Kismis", type="primary", width="stretch")

    if predict_clicked:
        # Pertahankan urutan fitur persis seperti FEATURES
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
        mlp_cls = int(mlp_pred[0])
        lr_cls = int(lr_pred[0])
        mlp_label = label_map[mlp_cls]
        lr_label = label_map[lr_cls]

        prob_kecimen = float(mlp_prob[0][0])
        prob_besni = float(mlp_prob[0][1])
        mlp_conf = max(prob_kecimen, prob_besni)
        lr_conf = float(lr_prob[0][lr_cls])

        st.markdown("### 🎯 Hasil Klasifikasi")
        res_col1, res_col2 = st.columns([1.35, 1.0])

        with res_col1:
            with st.container(border=True):
                st.markdown("#### 🧠 Model Utama: MLP Tuned `(128, 64)`")
                badge_cls = "badge-kecimen" if mlp_label == "Kecimen" else "badge-besni"
                st.markdown(
                    f"""
                    <span class="result-badge {badge_cls}">Varietas: {mlp_label} (Kelas {mlp_cls})</span>
                    <div class="big-conf">{mlp_conf * 100:.2f}%</div>
                    <div class="conf-caption">Tingkat keyakinan (<em>confidence score</em>) model MLP Tuned</div>
                    """,
                    unsafe_allow_html=True,
                )

                m1, m2 = st.columns(2)
                m1.metric("Probabilitas Kecimen (0)", f"{prob_kecimen * 100:.2f}%")
                m2.metric("Probabilitas Besni (1)", f"{prob_besni * 100:.2f}%")

                st.caption("Distribusi Probabilitas — Kecimen (0):")
                st.progress(prob_kecimen)
                st.caption("Distribusi Probabilitas — Besni (1):")
                st.progress(prob_besni)

        with res_col2:
            with st.container(border=True):
                st.markdown("#### 📏 Pembanding: Baseline & Ensemble Learning")
                lr_badge_cls = "badge-kecimen" if lr_label == "Kecimen" else "badge-besni"
                st.markdown(
                    f"""
                    <span class="result-badge {lr_badge_cls}">Logistic Regression: {lr_label} (Kelas {lr_cls})</span>
                    <div class="big-conf" style="color:#8A5233;">{lr_conf * 100:.2f}%</div>
                    <div class="conf-caption">Tingkat keyakinan model <em>baseline</em> linear</div>
                    """,
                    unsafe_allow_html=True,
                )

                comp_rows = [
                    {"Model": "MLP Tuned (Utama)", "Prediksi": mlp_label, "Keyakinan": f"{mlp_conf * 100:.2f}%"},
                    {"Model": "Logistic Regression", "Prediksi": lr_label, "Keyakinan": f"{lr_conf * 100:.2f}%"},
                ]
                if voting_model is not None:
                    v_pred, v_prob = predict_dataframe(input_df, scaler, voting_model)
                    v_cls = int(v_pred[0])
                    comp_rows.append({
                        "Model": "Soft Voting (MLP+LogReg)",
                        "Prediksi": label_map[v_cls],
                        "Keyakinan": f"{float(v_prob[0][v_cls]) * 100:.2f}%",
                    })
                if stacking_model is not None:
                    s_pred, s_prob = predict_dataframe(input_df, scaler, stacking_model)
                    s_cls = int(s_pred[0])
                    comp_rows.append({
                        "Model": "Stacking (MLP+LogReg+SVC)",
                        "Prediksi": label_map[s_cls],
                        "Keyakinan": f"{float(s_prob[0][s_cls]) * 100:.2f}%",
                    })

                st.dataframe(pd.DataFrame(comp_rows), width="stretch", hide_index=True)

                unique_preds = {r["Prediksi"] for r in comp_rows}
                if len(unique_preds) == 1:
                    st.success(f"✅ **Konsensus Penuh:** Seluruh model sepakat memprediksi varietas **{mlp_label}**.")
                else:
                    st.warning("⚠️ **Ada Perbedaan:** Model utama **MLP Tuned** memprediksi **" + mlp_label + "**, sementara pembanding berbeda.")

# ==============================================================================
# TAB 2: PREDIKSI MASSAL (BATCH)
# ==============================================================================
with tab2:
    st.markdown("### 📂 Prediksi Massal (*Batch Prediction*)")
    st.write("Ikuti 3 langkah di bawah untuk mengklasifikasikan banyak sampel kismis sekaligus menggunakan **MLP Tuned**.")

    step_c1, step_c2 = st.columns([1.0, 1.45])
    with step_c1:
        with st.container(border=True):
            st.markdown('<span class="step-pill">LANGKAH 1</span>', unsafe_allow_html=True)
            st.markdown("#### Unduh Template CSV")
            st.caption("Gunakan contoh 10 baris nyata dari *Raisin Dataset* (tanpa kolom `Class`) untuk menguji fitur prediksi massal.")
            if template_csv:
                st.download_button(
                    label="📥 Download Template CSV Contoh (10 Sampel)",
                    data=template_csv,
                    file_name="template_raisin_10_samples.csv",
                    mime="text/csv",
                    width="stretch",
                )

    with step_c2:
        with st.container(border=True):
            st.markdown('<span class="step-pill">LANGKAH 2</span>', unsafe_allow_html=True)
            st.markdown("#### Unggah File Data (`.csv` atau `.xlsx`)")
            st.caption("Pastikan file memuat 7 kolom fitur wajib: `Area`, `MajorAxisLength`, `MinorAxisLength`, `Eccentricity`, `ConvexArea`, `Extent`, `Perimeter`.")
            uploaded_file = st.file_uploader("Pilih file CSV atau Excel", type=["csv", "xlsx"], label_visibility="collapsed")

    if uploaded_file is not None:
        try:
            if uploaded_file.name.lower().endswith(".csv"):
                batch_df = pd.read_csv(uploaded_file)
            else:
                batch_df = pd.read_excel(uploaded_file)

            missing_cols = [col for col in FEATURES if col not in batch_df.columns]
            if missing_cols:
                st.error(
                    f"Kolom wajib tidak ditemukan: {', '.join(missing_cols)}. "
                    f"Pastikan file memiliki 7 kolom fitur: {', '.join(FEATURES)}."
                )
            elif batch_df[FEATURES].isnull().any().any():
                st.error("Terdapat nilai kosong (NaN) pada kolom fitur. Harap lengkapi data sebelum prediksi.")
            else:
                preds, probs = predict_dataframe(batch_df, scaler, mlp_model)
                lr_preds, lr_probs = predict_dataframe(batch_df, scaler, logreg_model)

                result_df = batch_df.copy()
                result_df["Prediksi_Kelas"] = preds
                result_df["Prediksi_Varietas"] = result_df["Prediksi_Kelas"].map({0: "Kecimen", 1: "Besni"})
                result_df["Probabilitas_Kecimen"] = probs[:, 0].round(4)
                result_df["Probabilitas_Besni"] = probs[:, 1].round(4)

                result_df["Prediksi_LogReg"] = pd.Series(lr_preds).map({0: "Kecimen", 1: "Besni"}).values
                result_df["Prob_Besni_LogReg"] = lr_probs[:, 1].round(4)

                if voting_model is not None:
                    v_preds, v_probs = predict_dataframe(batch_df, scaler, voting_model)
                    result_df["Prediksi_Voting"] = pd.Series(v_preds).map({0: "Kecimen", 1: "Besni"}).values
                    result_df["Prob_Besni_Voting"] = v_probs[:, 1].round(4)

                if stacking_model is not None:
                    s_preds, s_probs = predict_dataframe(batch_df, scaler, stacking_model)
                    result_df["Prediksi_Stacking"] = pd.Series(s_preds).map({0: "Kecimen", 1: "Besni"}).values
                    result_df["Prob_Besni_Stacking"] = s_probs[:, 1].round(4)

                total_rows = len(result_df)
                n_kecimen = int((preds == 0).sum())
                n_besni = int((preds == 1).sum())

                st.markdown("#### Ringkasan Hasil Prediksi")
                s1, s2, s3 = st.columns(3)
                with s1:
                    st.markdown(
                        f"""
                        <div class="soft-metric-card">
                            <div class="soft-metric-label">Total Sampel Diprediksi</div>
                            <div class="soft-metric-val">{total_rows}</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                with s2:
                    st.markdown(
                        f"""
                        <div class="soft-metric-card sage">
                            <div class="soft-metric-label">Prediksi Kecimen (0)</div>
                            <div class="soft-metric-val">{n_kecimen} <span style="font-size:0.95rem;color:#3B7A57;">({n_kecimen / total_rows * 100:.1f}%)</span></div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                with s3:
                    st.markdown(
                        f"""
                        <div class="soft-metric-card amber">
                            <div class="soft-metric-label">Prediksi Besni (1)</div>
                            <div class="soft-metric-val">{n_besni} <span style="font-size:0.95rem;color:#8E5410;">({n_besni / total_rows * 100:.1f}%)</span></div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

                with st.container(border=True):
                    st.markdown('<span class="step-pill">LANGKAH 3</span>', unsafe_allow_html=True)
                    st.markdown("#### Pratinjau & Unduh Hasil Prediksi")
                    st.dataframe(result_df, width="stretch")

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
    st.markdown("### 📊 Performa & Interpretasi Model")

    best_params = eval_json.get("mlp_best_params", {})
    p1, p2, p3, p4 = st.columns(4)
    p1.metric("Arsitektur Terbaik", str(tuple(best_params.get("hidden_layer_sizes", []))))
    p2.metric("Fungsi Aktivasi", str(best_params.get("activation", "-")))
    p3.metric("Regularisasi (alpha)", str(best_params.get("alpha", "-")))
    p4.metric("5-Fold CV ROC-AUC", f"{eval_json.get('mlp_best_cv_roc_auc', 0):.4f}")

    t_col1, t_col2 = st.columns(2)
    with t_col1:
        with st.container(border=True):
            st.markdown("#### 📋 Perbandingan 4 Model (Baseline, MLP & Ensemble)")
            st.dataframe(ensemble_df, width="stretch", hide_index=True)
    with t_col2:
        with st.container(border=True):
            st.markdown("#### 🏆 Peringkat *Permutation Feature Importance*")
            st.dataframe(perm_df, width="stretch", hide_index=True)

    st.markdown("#### 📈 Visualisasi Evaluasi & Analisis Lanjutan")
    g1, g2 = st.columns(2)
    with g1:
        with st.container(border=True):
            st.markdown("**1. Confusion Matrix: Logistic Regression vs MLP Tuned**")
            st.image(str(OUTPUTS_DIR / "confusion_matrix_comparison.png"), width="stretch")
            st.caption("Performa kedua model pada 180 data uji sangat berimbang, dengan MLP Tuned mencatat False Negative lebih rendah (8 vs 9).")

        with st.container(border=True):
            st.markdown("**3. Kurva Loss & Early Stopping MLP Terbaik**")
            st.image(str(OUTPUTS_DIR / "mlp_loss_curve.png"), width="stretch")
            st.caption("Kurva training loss menurun mulus dan berhenti otomatis pada epoch ke-31 tanpa indikasi overfitting.")

    with g2:
        with st.container(border=True):
            st.markdown("**2. Perbandingan Kurva ROC pada Data Uji**")
            st.image(str(OUTPUTS_DIR / "roc_curve_comparison.png"), width="stretch")
            st.caption("Kedua model memiliki daya pisah probabilistik sangat tinggi dengan nilai ROC-AUC di atas 0,95.")

        with st.container(border=True):
            st.markdown("**4. Permutation Feature Importance (ROC-AUC & Accuracy Drop)**")
            st.image(str(OUTPUTS_DIR / "permutation_feature_importance.png"), width="stretch")
            st.caption("Fitur Perimeter menjadi penentu paling dominan dalam klasifikasi varietas Kecimen dan Besni.")

    ensemble_img_path = OUTPUTS_DIR / "ensemble_comparison.png"
    if ensemble_img_path.exists():
        with st.container(border=True):
            st.markdown("**5. Perbandingan Model Dasar vs Ensemble Learning (SubCPMK 0714)**")
            st.image(str(ensemble_img_path), width="stretch")
            st.caption("Stacking Classifier mencapai skor 5-Fold CV ROC-AUC tertinggi (0,9230), melampaui MLP Tuned (0,9213) dan Logistic Regression (0,9169).")
