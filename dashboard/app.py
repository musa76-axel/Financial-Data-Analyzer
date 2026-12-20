from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from config import DATA_DIR, DEFAULT_CURRENCY, REQUIRED_LEDGER_COLUMNS
from dashboard.components.ledger import (
    render_bridge_output,
    render_kpi_row,
    render_ledger_overview,
    render_sidebar_controls,
)

st.set_page_config(
    page_title="FinScope | Financial Data Analyzer",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)


def _init_state() -> None:
    st.session_state.setdefault("dataset", None)
    st.session_state.setdefault("dataset_name", "No dataset loaded")
    st.session_state.setdefault("currency", DEFAULT_CURRENCY)
    st.session_state.setdefault("cpp_result", None)
    st.session_state.setdefault("r_result", None)


def _load_sample_data() -> pd.DataFrame:
    csv_files = sorted(DATA_DIR.glob("*.csv")) if DATA_DIR.exists() else []
    if csv_files:
        return pd.read_csv(csv_files[0])

    periods = [f"2026-{m:02d}" for m in range(1, 11)]
    revenue = [120_000, 126_500, 124_000, 133_200, 141_000, 139_800, 148_500, 152_100, 156_400, 162_000]
    expenses = [84_000, 86_200, 87_500, 90_100, 93_400, 92_000, 95_800, 97_200, 99_500, 101_400]
    return pd.DataFrame(
        {
            "period": periods,
            "revenue": revenue,
            "expenses": expenses,
            "net_cashflow": [r - e for r, e in zip(revenue, expenses)],
        }
    )


def _missing_columns(df: pd.DataFrame) -> list[str]:
    present = {col.lower() for col in df.columns}
    return [col for col in REQUIRED_LEDGER_COLUMNS if col not in present]


def _call_adapter(module_name: str, func_name: str, **kwargs) -> dict:
    try:
        mod = __import__(module_name, fromlist=[func_name])
        return getattr(mod, func_name)(**kwargs)
    except (ImportError, AttributeError):
        return {
            "ok": False,
            "message": f"Adapter `{module_name}.{func_name}` is not wired yet.",
            "stderr": "",
        }


def main() -> None:
    _init_state()
    st.title("FinScope")
    st.caption("Financial Data Analyzer — `feat/software-development`")

    uploaded_file, use_sample, window_size = render_sidebar_controls()

    if uploaded_file is not None:
        df = pd.read_csv(uploaded_file)
        missing = _missing_columns(df)
        if missing:
            st.error(f"Missing required columns: {', '.join(missing)}")
            return
        st.session_state.dataset = df
        st.session_state.dataset_name = uploaded_file.name
    elif use_sample or st.session_state.dataset is None:
        st.session_state.dataset = _load_sample_data()
        st.session_state.dataset_name = "sample_ledger"

    df: pd.DataFrame = st.session_state.dataset
    render_kpi_row(df, currency=st.session_state.currency)

    tab_overview, tab_r, tab_cpp = st.tabs(
        ["Overview & Ledger", "R Statistical Layer", "C++ Compute Engine"]
    )

    with tab_overview:
        render_ledger_overview(df, st.session_state.dataset_name)

    with tab_r:
        if st.button("Run R Diagnostics", type="primary", key="btn_run_r"):
            with st.spinner("Running R adapter..."):
                st.session_state.r_result = _call_adapter(
                    "src.adapters.r_bridge", "run_r_diagnostics", df=df, window=window_size
                )
        render_bridge_output(
            "R Statistical Layer Output",
            "Click **Run R Diagnostics** to inspect R-side summaries.",
            st.session_state.r_result,
        )

    with tab_cpp:
        if st.button("Run C++ Routine", type="primary", key="btn_run_cpp"):
            with st.spinner("Running C++ adapter..."):
                st.session_state.cpp_result = _call_adapter(
                    "src.adapters.cpp_bridge", "run_cpp_metrics", df=df
                )
        render_bridge_output(
            "C++ Compute Engine Output",
            "Click **Run C++ Routine** to execute the native metrics pass.",
            st.session_state.cpp_result,
        )


if __name__ == "__main__":
    main()
