"""
Retail Analytics — Business Overview
====================================

Streamlit dashboard page 1: high-level KPIs, revenue trends, geography,
top products, and category performance for the UK Online Retail dataset.
"""

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from utils import (
    load_category_performance,
    load_country_revenue,
    load_kpis,
    load_monthly_revenue,
    load_product_revenue,
)

# ---------------------- page config ----------------------

st.set_page_config(
    page_title="Retail Analytics — Overview",
    page_icon="🛒",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ---------------------- header ----------------------

st.title("🛒 Retail Analytics Dashboard")
st.markdown(
    "Exploratory analysis of the **UK Online Retail dataset** "
    "(Dec 2010 – Dec 2011), a UK-based online gift retailer with "
    "transactions across 38 countries."
)


# ---------------------- KPI cards ----------------------

kpis = load_kpis()

st.subheader("Headline metrics")

col1, col2, col3, col4 = st.columns(4)
col1.metric(
    label="Net Revenue",
    value=f"£{kpis['net_revenue'] / 1e6:.2f}M",
    help="Total revenue after returns",
)
col2.metric(
    label="Customers",
    value=f"{kpis['unique_customers']:,}",
)
col3.metric(
    label="Avg Order Value",
    value=f"£{kpis['aov']:.2f}",
)
col4.metric(
    label="Return Rate",
    value=f"{kpis['return_rate_pct']:.2f}%",
    help="Returns as % of gross sales",
)

col5, col6, col7, col8 = st.columns(4)
col5.metric(
    label="Gross Sales",
    value=f"£{kpis['gross_sales'] / 1e6:.2f}M",
)
col6.metric(
    label="Total Returns",
    value=f"£{kpis['total_returns'] / 1e3:.0f}K",
)
col7.metric(
    label="Unique Orders",
    value=f"{kpis['unique_invoices']:,}",
)
col8.metric(
    label="Countries",
    value=kpis["countries"],
)

st.caption(
    f"Data window: {kpis['date_min']} to {kpis['date_max']} "
    f"| {kpis['unique_products']:,} unique products"
)

st.divider()


# ---------------------- revenue trends ----------------------

st.subheader("Revenue Over Time")
st.markdown(
    "Sales (positive) and returns (negative) by month, with the net trend line. "
    "Strong Q4 seasonality is visible — November is the peak."
)

monthly = load_monthly_revenue()

fig_revenue = go.Figure()
fig_revenue.add_trace(
    go.Bar(
        x=monthly["YearMonth"],
        y=monthly["Sales"],
        name="Sales",
        marker_color="#2E86AB",
    )
)
fig_revenue.add_trace(
    go.Bar(
        x=monthly["YearMonth"],
        y=monthly["Returns"],
        name="Returns",
        marker_color="#E63946",
    )
)
fig_revenue.add_trace(
    go.Scatter(
        x=monthly["YearMonth"],
        y=monthly["Net"],
        name="Net revenue",
        mode="lines+markers",
        line=dict(color="#1D3557", width=3),
        marker=dict(size=8),
    )
)
fig_revenue.update_layout(
    xaxis_title="Month",
    yaxis_title="Revenue (£)",
    barmode="relative",
    template="plotly_white",
    height=420,
    legend=dict(x=0.01, y=0.99, bgcolor="rgba(255,255,255,0.8)"),
    margin=dict(t=20, b=40, l=40, r=20),
)
st.plotly_chart(fig_revenue, use_container_width=True)

st.divider()


# ---------------------- geographic ----------------------

st.subheader("Revenue by Country")
st.markdown(
    "The UK dominates (it's a UK-based shop), so we show two views: "
    "the top markets including UK, and the rest of the world."
)

country = load_country_revenue()

tab1, tab2 = st.tabs(["Top 10 (incl. UK)", "Top 15 (excl. UK)"])

with tab1:
    top10 = country.head(10).sort_values("Revenue", ascending=True)
    fig_country_all = px.bar(
        top10,
        x="Revenue",
        y="Country",
        orientation="h",
        color="Revenue",
        color_continuous_scale="Blues",
        text="Revenue",
    )
    fig_country_all.update_traces(
        texttemplate="£%{text:,.0f}", textposition="outside"
    )
    fig_country_all.update_layout(
        template="plotly_white",
        height=450,
        showlegend=False,
        coloraxis_showscale=False,
        margin=dict(t=20, b=40, l=40, r=20),
    )
    st.plotly_chart(fig_country_all, use_container_width=True)

with tab2:
    non_uk = country[country["Country"] != "United Kingdom"].head(15)
    non_uk_sorted = non_uk.sort_values("Revenue", ascending=True)
    fig_country_intl = px.bar(
        non_uk_sorted,
        x="Revenue",
        y="Country",
        orientation="h",
        color="Revenue",
        color_continuous_scale="Blues",
        text="Revenue",
    )
    fig_country_intl.update_traces(
        texttemplate="£%{text:,.0f}", textposition="outside"
    )
    fig_country_intl.update_layout(
        template="plotly_white",
        height=500,
        showlegend=False,
        coloraxis_showscale=False,
        margin=dict(t=20, b=40, l=40, r=20),
    )
    st.plotly_chart(fig_country_intl, use_container_width=True)

st.divider()


# ---------------------- top products ----------------------

st.subheader("Top Products")
st.markdown(
    "Best-selling products by net revenue. Colour indicates return rate — "
    "red bars are high-revenue products that are also being returned at "
    "elevated rates, worth a closer look."
)

products = load_product_revenue()
top_products = products.sort_values("NetRevenue", ascending=False).head(15).copy()
top_products["ShortName"] = top_products["Description"].str[:40] + "..."
top_products = top_products.sort_values("NetRevenue", ascending=True)

fig_products = px.bar(
    top_products,
    x="NetRevenue",
    y="ShortName",
    orientation="h",
    color="ReturnRate",
    color_continuous_scale="RdYlGn_r",
    labels={
        "NetRevenue": "Net revenue (£)",
        "ShortName": "Product",
        "ReturnRate": "Return %",
    },
    text="NetRevenue",
    hover_data={"Description": True, "ShortName": False},
)
fig_products.update_traces(
    texttemplate="£%{text:,.0f}", textposition="outside"
)
fig_products.update_layout(
    template="plotly_white",
    height=550,
    margin=dict(t=20, b=40, l=40, r=20),
)
st.plotly_chart(fig_products, use_container_width=True)

st.divider()


# ---------------------- categories ----------------------

st.subheader("Category Performance")
st.markdown(
    "Net revenue by product category. Colour indicates return rate — "
    "green is healthy, red flags categories where customers return items "
    "more often than average."
)

categories = load_category_performance()

col_a, col_b = st.columns(2)

with col_a:
    cats_sorted = categories.sort_values("NetRevenue", ascending=True)
    fig_cat_bar = px.bar(
        cats_sorted,
        x="NetRevenue",
        y="Category",
        orientation="h",
        color="ReturnRatePct",
        color_continuous_scale="RdYlGn_r",
        text="NetRevenue",
        labels={"NetRevenue": "Net revenue (£)", "ReturnRatePct": "Return %"},
    )
    fig_cat_bar.update_traces(
        texttemplate="£%{text:,.0f}", textposition="outside"
    )
    fig_cat_bar.update_layout(
        template="plotly_white",
        height=500,
        margin=dict(t=20, b=40, l=40, r=20),
    )
    st.plotly_chart(fig_cat_bar, use_container_width=True)

with col_b:
    cats_no_other = categories[categories["Category"] != "Other"]
    fig_cat_tree = px.treemap(
        cats_no_other,
        path=["Category"],
        values="NetRevenue",
        color="ReturnRatePct",
        color_continuous_scale="RdYlGn_r",
        labels={"ReturnRatePct": "Return %"},
    )
    fig_cat_tree.update_traces(textinfo="label+value+percent root")
    fig_cat_tree.update_layout(
        height=500, margin=dict(t=20, b=20, l=20, r=20)
    )
    st.plotly_chart(fig_cat_tree, use_container_width=True)

st.divider()


# ---------------------- footer ----------------------

st.markdown(
    "👉 Use the sidebar to switch to the **Customer Analysis** page for "
    "RFM segmentation and per-customer profiles."
)
st.caption(
    "Built with Streamlit and Plotly · "
    "Data: UCI ML Repository ([source](https://archive.ics.uci.edu/dataset/352/online+retail))"
)