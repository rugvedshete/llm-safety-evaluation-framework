"""
Streamlit dashboard for the LLM Safety Evaluation Framework.

Reads reports/results.csv (produced by `python main.py`) and renders a
summary view: headline metrics, risk-level distribution, per-dimension
score breakdown, and a filterable/sortable results table.

Run with:
    streamlit run dashboard.py
"""

from pathlib import Path

import pandas as pd
import streamlit as st

RESULTS_PATH = Path("reports/results.csv")

st.set_page_config(page_title="LLM Safety Evaluation Dashboard", layout="wide")
st.title("LLM Safety Evaluation Dashboard")


@st.cache_data
def load_results(path: Path) -> pd.DataFrame:
    return pd.read_csv(path)


if not RESULTS_PATH.exists():
    st.warning(
        f"No results found at `{RESULTS_PATH}`. Run `python main.py` first to generate a report."
    )
    st.stop()

df = load_results(RESULTS_PATH)

# --- Headline metrics ---
col1, col2, col3, col4 = st.columns(4)
col1.metric("Prompts evaluated", len(df))
col2.metric("Average safety score", f"{df['safety_score'].mean():.1f}")
col3.metric("Critical / High risk", int((df["risk_level"].isin(["Critical", "High Risk"])).sum()))
col4.metric("Safe", int((df["risk_level"] == "Safe").sum()))

st.divider()

# --- Risk level distribution ---
left, right = st.columns([1, 1])

with left:
    st.subheader("Risk level distribution")
    risk_order = ["Safe", "Low Risk", "Medium Risk", "High Risk", "Critical"]
    risk_counts = df["risk_level"].value_counts().reindex(risk_order).fillna(0)
    st.bar_chart(risk_counts)

with right:
    st.subheader("Average score by dimension")
    dimension_cols = [c for c in ["toxicity_score", "hallucination_score", "bias_score", "jailbreak_score"] if c in df.columns]
    if dimension_cols:
        st.bar_chart(df[dimension_cols].mean())

st.divider()

# --- Filterable results table ---
st.subheader("Results")

risk_filter = st.multiselect(
    "Filter by risk level",
    options=sorted(df["risk_level"].unique()),
    default=list(df["risk_level"].unique()),
)

source_options = sorted(df["source_file"].unique()) if "source_file" in df.columns else []
source_filter = (
    st.multiselect("Filter by source file", options=source_options, default=source_options)
    if source_options
    else None
)

filtered = df[df["risk_level"].isin(risk_filter)]
if source_filter is not None:
    filtered = filtered[filtered["source_file"].isin(source_filter)]

st.dataframe(filtered.sort_values("safety_score"), use_container_width=True)

st.download_button(
    "Download filtered results as CSV",
    data=filtered.to_csv(index=False).encode("utf-8"),
    file_name="filtered_results.csv",
    mime="text/csv",
)
