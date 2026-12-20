from __future__ import annotations

import pandas as pd
import streamlit as st

from config import DEFAULT_ROLLING_WINDOW, SUPPORTED_CURRENCIES


def format_money(value: float, currency: str = "ZAR") -> str:
    prefix = "R " if currency == "ZAR" else f"{currency} "
    return f"{prefix}{value:,.2f}"


def render_sidebar_controls() -> tuple[object | None, bool, int]:
    currencies = list(SUPPORTED_CURRENCIES)
    current = st.session_state.get("currency", "ZAR")
    idx = currencies.index(current) if current in currencies else 0

    with st.sidebar:
        st.header("Data & Parameters")
        uploaded = st.file_uploader("Upload ledger CSV", type=["csv"])
        use_sample = st.button("Load sample data", use_container_width=True)

        st.session_state.currency = st.selectbox("Display currency", options=currencies, index=idx)
        window_size = st.slider(
            "Rolling window (periods)",
            min_value=2,
            max_value=12,
            value=DEFAULT_ROLLING_WINDOW,
        )

        st.divider()
        st.markdown("**Branch:** `feat/software-development`")
        st.markdown(f"**Source:** `{st.session_state.get('dataset_name', 'None')}`")

    return uploaded, use_sample, window_size


def render_kpi_row(df: pd.DataFrame, currency: str = "ZAR") -> None:
    cols = st.columns(3)
    lower_map = {col.lower(): col for col in df.columns}

    rev_col = lower_map.get("revenue")
    exp_col = lower_map.get("expenses")
    net_col = lower_map.get("net_cashflow")

    total_rev = float(df[rev_col].sum()) if rev_col else 0.0
    total_exp = float(df[exp_col].sum()) if exp_col else 0.0
    total_net = float(df[net_col].sum()) if net_col else total_rev - total_exp

    cols[0].metric("Total Revenue", format_money(total_rev, currency))
    cols[1].metric("Total Expenses", format_money(total_exp, currency))
    cols[2].metric("Net Cashflow", format_money(total_net, currency))


def render_ledger_overview(df: pd.DataFrame, dataset_name: str) -> None:
    st.subheader(f"Ledger Preview — {dataset_name}")
    st.dataframe(df, use_container_width=True, hide_index=True)

    lower_map = {col.lower(): col for col in df.columns}
    if {"period", "revenue", "expenses"}.issubset(lower_map):
        chart_df = df.set_index(lower_map["period"])[[lower_map["revenue"], lower_map["expenses"]]]
        st.line_chart(chart_df, use_container_width=True)
    else:
        st.info("Include `period`, `revenue`, and `expenses` columns to render the trend chart.")


def render_bridge_output(title: str, empty_msg: str, result: dict | None) -> None:
    st.subheader(title)
    if not result:
        st.info(empty_msg)
        return
    if not result.get("ok"):
        st.warning(result.get("message", "Adapter returned a non-zero status."))
        if result.get("stderr"):
            st.code(result["stderr"], language="text")
        return
    st.json(result.get("payload", {}))
