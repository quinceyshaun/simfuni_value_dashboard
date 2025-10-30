import os
import pandas as pd
import streamlit as st
import plotly.express as px

st.set_page_config(page_title="Simfuni Value Dashboard", page_icon="📈", layout="wide")

# Branding helpers
def show_logo():
    logo_paths = ["assets/logo.png", "assets/logo.svg"]
    for p in logo_paths:
        if os.path.exists(p):
            st.sidebar.image(p, use_container_width=True)
            return
    st.sidebar.markdown("**Simfuni Value Dashboard**")

def inject_css():
    css_path = "assets/brand.css"
    if os.path.exists(css_path):
        with open(css_path, "r", encoding="utf-8") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

show_logo()
inject_css()

st.title("Simfuni Value Dashboard")
st.caption("Upload a CSV to visualize the value Simfuni delivers. Replace branding via assets/logo.(png|svg) and .streamlit/config.toml.")

with st.expander("CSV format & template", expanded=False):
    st.markdown(
        """
Required columns (case sensitive):
- Customer (text)
- Date (YYYY-MM-DD)
- Transactions (integer)
- Revenue (number) - revenue processed or enabled
- CostSavings (number) - operational/admin cost reduction
- PaymentSuccessRate (0-100) - percentage
- AvgProcessingSeconds (number) - optional

A sample file is included in the repo under sample_data/simfuni_sample.csv.
"""
    )

uploaded = st.file_uploader("Upload CSV", type=["csv"], help="Drop your monthly or weekly CSV export here.")

@st.cache_data
def load_df(file):
    df = pd.read_csv(file)
    # Normalize and validate
    expected = ["Customer","Date","Transactions","Revenue","CostSavings","PaymentSuccessRate"]
    for col in expected:
        if col not in df.columns:
            raise ValueError(f"Missing required column: {col}")
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
    df = df.dropna(subset=["Date"])
    numeric_cols = ["Transactions","Revenue","CostSavings","PaymentSuccessRate"]
    for c in numeric_cols:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    if "AvgProcessingSeconds" in df.columns:
        df["AvgProcessingSeconds"] = pd.to_numeric(df["AvgProcessingSeconds"], errors="coerce")
    return df

if uploaded:
    try:
        df = load_df(uploaded)
        # Filters
        customers = sorted(df["Customer"].dropna().unique().tolist())
        c1, c2, c3 = st.columns([1,1,2])
        with c1:
            customer_filter = st.multiselect("Customers", options=customers, default=customers)
        with c2:
            min_date, max_date = df["Date"].min(), df["Date"].max()
            date_range = st.date_input("Date range", value=(min_date.date(), max_date.date()))
        # Apply filters
        dff = df[df["Customer"].isin(customer_filter)].copy()
        dff = dff[(dff["Date"] >= pd.to_datetime(date_range[0])) & (dff["Date"] <= pd.to_datetime(date_range[1]))]

        # KPIs
        total_tx = int(dff["Transactions"].sum())
        total_rev = float(dff["Revenue"].sum())
        total_savings = float(dff["CostSavings"].sum())
        avg_success = float(dff["PaymentSuccessRate"].mean()) if len(dff) else 0.0
        avg_proc = float(dff.get("AvgProcessingSeconds", pd.Series(dtype=float)).mean()) if "AvgProcessingSeconds" in dff.columns and len(dff) else None

        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Total Transactions", f"{total_tx:,}")
        k2.metric("Total Revenue Enabled", f"${total_rev:,.0f}")
        k3.metric("Total Cost Savings", f"${total_savings:,.0f}")
        k4.metric("Avg Payment Success", f"{avg_success:.1f}%")
        if avg_proc is not None:
            st.info(f"Average Processing Time: {avg_proc:.2f} seconds", icon="⏱️")

        # Time series
        ts = dff.groupby("Date", as_index=False).agg({
            "Transactions":"sum",
            "Revenue":"sum",
            "CostSavings":"sum",
            "PaymentSuccessRate":"mean"
        })
        if not ts.empty:
            cA, cB = st.columns(2)
            with cA:
                fig1 = px.line(ts, x="Date", y=["Revenue","CostSavings"], markers=True, title="Value Over Time (Revenue & Cost Savings)")
                st.plotly_chart(fig1, use_container_width=True)
            with cB:
                fig2 = px.line(ts, x="Date", y="Transactions", markers=True, title="Transactions Over Time")
                st.plotly_chart(fig2, use_container_width=True)

        # By customer
        by_cust = dff.groupby("Customer", as_index=False).agg({
            "Transactions":"sum",
            "Revenue":"sum",
            "CostSavings":"sum",
            "PaymentSuccessRate":"mean"
        }).sort_values("Revenue", ascending=False)
        st.subheader("Customer Breakdown")
        fig3 = px.bar(by_cust, x="Customer", y="Revenue", title="Revenue by Customer")
        st.plotly_chart(fig3, use_container_width=True)
        st.dataframe(by_cust)

        # Downloads
        @st.cache_data
        def to_csv(df_obj):
            return df_obj.to_csv(index=False).encode("utf-8")
        st.download_button("Download customer breakdown (CSV)", data=to_csv(by_cust), file_name="simfuni_customer_breakdown.csv", mime="text/csv")

        st.success("Dashboard updated. Replace branding via assets and .streamlit/theme.")

    except Exception as e:
        st.error(f"Could not process the CSV: {e}")
else:
    st.info("Upload a CSV to get started. Or try the sample file in sample_data/simfuni_sample.csv.")
