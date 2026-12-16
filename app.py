"""
RaisinScan — Klasifikasi Varietas Kismis (Kecimen vs Besni)
Kelompok Melati · Mata Kuliah Pembelajaran Mesin (INF11123) · UMRAH

Menggunakan Streamlit Custom Components v2 (st.components.v2.component)
dengan tata letak Bento 3-kolom asimetris yang dihubungkan langsung ke
artefak model Python asli (scaler.joblib, mlp_best_model.joblib,
logreg_baseline.joblib, voting_model.joblib, dan stacking_model.joblib).
"""

from __future__ import annotations

from pathlib import Path

import streamlit as st

from bento_data import (
    PRESETS,
    compute_live_prediction,
    load_static_bundle,
    pick_random_sample,
    run_batch_prediction,
)

st.set_page_config(
    page_title="RaisinScan — Klasifikasi Varietas Kismis (MLP)",
    page_icon=":material/eco:",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Sembunyikan toolbar bawaan Streamlit agar bingkai dashboard Bento tampil utuh & bersih
st.html(
    """
    <style>
    header[data-testid="stHeader"],
    div[data-testid="stToolbar"],
    .stDeployButton,
    #MainMenu,
    footer {
        display: none !important;
    }
    .block-container {
        max-width: 1420px !important;
        padding-top: 0.9rem !important;
        padding-bottom: 1.4rem !important;
        padding-left: 1.1rem !important;
        padding-right: 1.1rem !important;
    }
    </style>
    """
)

UI_DIR = Path(__file__).resolve().parent / "ui"
_CSS = (UI_DIR / "styles.css").read_text(encoding="utf-8")
_JS = (UI_DIR / "app.js").read_text(encoding="utf-8")
_HTML = '<div id="app-root">\n</div>'

_BENTO_DASHBOARD = st.components.v2.component(
    "raisin_bento_dashboard",
    html=_HTML,
    css=_CSS,
    js=_JS,
)

# Inisialisasi session_state aplikasi
st.session_state.setdefault("active_inputs", dict(PRESETS["besni"]["values"]))
st.session_state.setdefault("active_preset", "besni")
st.session_state.setdefault("random_seed_counter", 0)
st.session_state.setdefault("random_caption", "")
st.session_state.setdefault("batch_result", None)

COMP_KEY = "bento_main"


def _read_comp_attr(field: str):
    state_obj = st.session_state.get(COMP_KEY)
    if isinstance(state_obj, dict):
        return state_obj.get(field)
    if state_obj is not None:
        return getattr(state_obj, field, None)
    return None


def _on_inputs_change():
    incoming = _read_comp_attr("inputs")
    if isinstance(incoming, dict) and isinstance(incoming.get("values"), dict):
        st.session_state["active_inputs"] = incoming["values"]
        st.session_state["active_preset"] = incoming.get("preset", "custom")
        if st.session_state["active_preset"] != "random":
            st.session_state["random_caption"] = ""


def _on_random_trigger():
    st.session_state["random_seed_counter"] += 1
    picked = pick_random_sample(st.session_state["random_seed_counter"])
    st.session_state["active_inputs"] = picked["values"]
    st.session_state["active_preset"] = "random"
    st.session_state["random_caption"] = (
        f"Sampel nyata baris #{picked['row_index'] + 1} dari 900 data (Label asli: {picked['actual_class']})"
    )


def _on_batch_trigger():
    payload = _read_comp_attr("batch_upload")
    if isinstance(payload, dict) and payload.get("name") and payload.get("b64"):
        st.session_state["batch_result"] = run_batch_prediction(payload["name"], payload["b64"])


static_bundle = load_static_bundle()
live_bundle = compute_live_prediction(st.session_state["active_inputs"])

_BENTO_DASHBOARD(
    key=COMP_KEY,
    data={
        "static": static_bundle,
        "live": live_bundle,
        "active_preset": st.session_state["active_preset"],
        "random_caption": st.session_state["random_caption"],
        "batch": st.session_state["batch_result"],
    },
    on_inputs_change=_on_inputs_change,
    on_pick_random_change=_on_random_trigger,
    on_batch_upload_change=_on_batch_trigger,
)
