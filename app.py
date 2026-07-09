"""
Global Superstore — Interactive Business Intelligence Dashboard
DevelopersHub Corporation — Data Science & Analytics Internship (Task 5)

Run with:
    streamlit run app.py
"""

import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px

# ----------------------------------------------------------------------------
# Page configuration
# ----------------------------------------------------------------------------
st.set_page_config(
    page_title="Global Superstore Dashboard",
    page_icon="\U0001F4CA",
    layout="wide",
    initial_sidebar_state="expanded",
)

DATA_PATH = "Global_Superstore.csv"


# ----------------------------------------------------------------------------
# Data loading & cleaning (cached so filtering doesn't reload from disk)
# ----------------------------------------------------------------------------
@st.cache_data
def load_data(path: str) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["Order Date", "Ship Date"])

    # --- Cleaning ---
    df = df.drop_duplicates()
    df["Ship Mode"] = df["Ship Mode"].fillna("Unknown")

    # Guard against any negative/zero sales rows sneaking in from bad data entry
    df = df[df["Sales"] > 0]

    # Derived columns used across the dashboard
    df["Year"] = df["Order Date"].dt.year
    df["YearMonth"] = df["Order Date"].dt.to_period("M").dt.to_timestamp()
    df["Profit Margin"] = df["Profit"] / df["Sales"]

    return df


try:
    df = load_data(DATA_PATH)
except FileNotFoundError:
    st.error(
        f"Couldn't find `{DATA_PATH}`. Place the Global Superstore CSV in the same "
        f"folder as this app (or update DATA_PATH above) and rerun."
    )
    st.stop()


# ----------------------------------------------------------------------------
# Sidebar filters
# ----------------------------------------------------------------------------
st.sidebar.header("\U0001F50D Filters")

min_year, max_year = int(df["Year"].min()), int(df["Year"].max())
year_range = st.sidebar.slider(
    "Year Range", min_value=min_year, max_value=max_year,
    value=(min_year, max_year)
)

region_options = sorted(df["Region"].unique())
selected_regions = st.sidebar.multiselect("Region", region_options, default=region_options)

category_options = sorted(df["Category"].unique())
selected_categories = st.sidebar.multiselect("Category", category_options, default=category_options)

# Sub-Category options depend on the selected Category, so recompute dynamically
subcat_pool = df[df["Category"].isin(selected_categories)]["Sub-Category"].unique()
subcat_options = sorted(subcat_pool)
selected_subcats = st.sidebar.multiselect("Sub-Category", subcat_options, default=subcat_options)

segment_options = sorted(df["Segment"].unique())
selected_segments = st.sidebar.multiselect("Segment", segment_options, default=segment_options)

st.sidebar.markdown("---")
if st.sidebar.button("Reset all filters"):
    st.rerun()

# Apply filters
mask = (
    df["Year"].between(year_range[0], year_range[1])
    & df["Region"].isin(selected_regions)
    & df["Category"].isin(selected_categories)
    & df["Sub-Category"].isin(selected_subcats)
    & df["Segment"].isin(selected_segments)
)
filtered = df.loc[mask]

if filtered.empty:
    st.warning("No data matches the selected filters. Try widening your selection.")
    st.stop()


# ----------------------------------------------------------------------------
# Header
# ----------------------------------------------------------------------------
st.title("\U0001F4CA Global Superstore \u2014 Business Intelligence Dashboard")
st.caption("Interactive sales, profit & segment performance analysis")


# ----------------------------------------------------------------------------
# KPI cards
# ----------------------------------------------------------------------------
total_sales = filtered["Sales"].sum()
total_profit = filtered["Profit"].sum()
total_orders = filtered["Order ID"].nunique()
avg_discount = filtered["Discount"].mean()
profit_margin_pct = (total_profit / total_sales * 100) if total_sales else 0

col1, col2, col3, col4 = st.columns(4)
col1.metric("\U0001F4B0 Total Sales", f"${total_sales:,.0f}")
col2.metric("\U0001F4C8 Total Profit", f"${total_profit:,.0f}", f"{profit_margin_pct:.1f}% margin")
col3.metric("\U0001F4E6 Total Orders", f"{total_orders:,}")
col4.metric("\U0001F3F7\uFE0F Avg Discount", f"{avg_discount*100:.1f}%")

st.markdown("---")


# ----------------------------------------------------------------------------
# Row 1: Monthly trend + Sales by Region
# ----------------------------------------------------------------------------
c1, c2 = st.columns((2, 1))

with c1:
    st.subheader("\U0001F4C5 Monthly Sales & Profit Trend")
    monthly = (
        filtered.groupby("YearMonth")
        .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
        .reset_index()
    )
    fig_trend = px.line(
        monthly, x="YearMonth", y=["Sales", "Profit"],
        labels={"value": "Amount ($)", "YearMonth": "Month", "variable": "Metric"},
        markers=True,
    )
    fig_trend.update_layout(legend_title_text="")
    st.plotly_chart(fig_trend, use_container_width=True)

with c2:
    st.subheader("\U0001F30D Sales by Region")
    region_sales = (
        filtered.groupby("Region")["Sales"].sum().sort_values(ascending=False).reset_index()
    )
    fig_region = px.pie(region_sales, names="Region", values="Sales", hole=0.45)
    fig_region.update_traces(textinfo="percent", showlegend=False)
    st.plotly_chart(fig_region, use_container_width=True)


# ----------------------------------------------------------------------------
# Row 2: Category/Sub-Category profit + Segment performance
# ----------------------------------------------------------------------------
c3, c4 = st.columns(2)

with c3:
    st.subheader("\U0001F4E6 Profit by Sub-Category")
    subcat_profit = (
        filtered.groupby(["Category", "Sub-Category"])["Profit"]
        .sum().sort_values().reset_index()
    )
    fig_subcat = px.bar(
        subcat_profit, x="Profit", y="Sub-Category", color="Category",
        orientation="h",
    )
    st.plotly_chart(fig_subcat, use_container_width=True)

with c4:
    st.subheader("\U0001F465 Sales & Profit by Segment")
    segment_perf = (
        filtered.groupby("Segment")
        .agg(Sales=("Sales", "sum"), Profit=("Profit", "sum"))
        .reset_index()
    )
    fig_segment = px.bar(
        segment_perf, x="Segment", y=["Sales", "Profit"], barmode="group",
        labels={"value": "Amount ($)", "variable": "Metric"},
    )
    st.plotly_chart(fig_segment, use_container_width=True)


# ----------------------------------------------------------------------------
# Row 3: Top 5 Customers by Sales
# ----------------------------------------------------------------------------
st.subheader("\U0001F3C6 Top 5 Customers by Sales")

top5_customers = (
    filtered.groupby("Customer Name")["Sales"].sum()
    .sort_values(ascending=False).head(5).reset_index()
)

c5, c6 = st.columns((1, 1))
with c5:
    fig_top5 = px.bar(
        top5_customers.sort_values("Sales"), x="Sales", y="Customer Name",
        orientation="h", text_auto=".2s", color="Sales", color_continuous_scale="Blues",
    )
    fig_top5.update_layout(coloraxis_showscale=False)
    st.plotly_chart(fig_top5, use_container_width=True)

with c6:
    st.dataframe(
        top5_customers.style.format({"Sales": "${:,.2f}"}),
        use_container_width=True,
        hide_index=True,
    )


# ----------------------------------------------------------------------------
# Row 4: Discount impact on profit margin (the key business insight)
# ----------------------------------------------------------------------------
st.markdown("---")
st.subheader("\U0001F4A1 The Insight That Matters: Discount vs. Profit Margin")

discount_bins = [-0.01, 0, 0.1, 0.2, 0.3, 0.4, 1.0]
discount_labels = ["0%", "1-10%", "11-20%", "21-30%", "31-40%", "40%+"]
filtered_disc = filtered.copy()
filtered_disc["Discount Band"] = pd.cut(
    filtered_disc["Discount"], bins=discount_bins, labels=discount_labels
)

margin_by_discount = (
    filtered_disc.groupby("Discount Band", observed=True)["Profit Margin"]
    .mean().reset_index()
)
fig_margin = px.bar(
    margin_by_discount, x="Discount Band", y="Profit Margin",
    color="Profit Margin", color_continuous_scale="RdYlGn",
    labels={"Profit Margin": "Avg Profit Margin"},
)
fig_margin.update_layout(coloraxis_showscale=False, yaxis_tickformat=".0%")
st.plotly_chart(fig_margin, use_container_width=True)

high_disc_margin = filtered[filtered["Discount"] > 0.3]["Profit Margin"].mean()
if pd.notna(high_disc_margin):
    st.caption(
        f"Orders with discounts above 30% average a **{high_disc_margin*100:.0f}%** "
        f"profit margin in the current selection \u2014 that's a pricing conversation, not just a chart."
    )


# ----------------------------------------------------------------------------
# Raw data (optional expandable view)
# ----------------------------------------------------------------------------
with st.expander("\U0001F50E View filtered raw data"):
    st.dataframe(filtered, use_container_width=True)
    st.download_button(
        "Download filtered data as CSV",
        filtered.to_csv(index=False).encode("utf-8"),
        file_name="filtered_superstore_data.csv",
        mime="text/csv",
    )
