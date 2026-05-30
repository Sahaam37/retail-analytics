"""
Retail Analytics — Customer Analysis
====================================

Streamlit dashboard page 2: RFM segment overview and a customer lookup
that surfaces a profile, segment-specific recommendations, purchase
history, and product breakdowns for any individual customer.
"""

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from utils import (
    SEGMENT_RECOMMENDATIONS,
    load_clean_data,
    load_rfm,
    load_rfm_segments,
)

# ---------------------- page config ----------------------

st.set_page_config(
    page_title="Customer Analysis",
    page_icon="👥",
    layout="wide",
    initial_sidebar_state="expanded",
)


# ---------------------- caching: only load once ----------------------

@st.cache_data
def get_rfm():
    return load_rfm()


@st.cache_data
def get_segments():
    return load_rfm_segments()


@st.cache_data
def get_clean_data():
    # Only the columns we actually need, to keep memory light
    df = load_clean_data()
    cols = [
        "CustomerID", "InvoiceNo", "InvoiceDate", "StockCode", "Description",
        "Quantity", "UnitPrice", "Revenue", "Country", "IsReturn",
        "IsProduct", "Category",
    ]
    keep = [c for c in cols if c in df.columns]
    return df[keep].copy()


# ---------------------- header ----------------------

st.title("👥 Customer Analysis")
st.markdown(
    "RFM (Recency, Frequency, Monetary) segmentation across the customer "
    "base, plus a per-customer lookup for individual profiles."
)


# ---------------------- segment overview ----------------------

st.subheader("Segments at a glance")

rfm = get_rfm()
segments = get_segments()

col1, col2, col3 = st.columns(3)
col1.metric("Total customers", f"{len(rfm):,}")
col2.metric("Segments identified", len(segments))
top_seg = segments.iloc[0]
col3.metric(
    f"Top segment: {top_seg['Segment']}",
    f"£{top_seg['TotalRevenue'] / 1e6:.2f}M",
    help=f"{int(top_seg['Customers'])} customers",
)

# Side-by-side: revenue bar + treemap of customer count
col_a, col_b = st.columns(2)

with col_a:
    segs_sorted = segments.sort_values("TotalRevenue", ascending=True)
    fig_seg_bar = px.bar(
        segs_sorted,
        x="TotalRevenue",
        y="Segment",
        orientation="h",
        color="Customers",
        color_continuous_scale="Blues",
        text="TotalRevenue",
        labels={"TotalRevenue": "Total revenue (£)", "Customers": "# customers"},
        title="Revenue by Segment",
    )
    fig_seg_bar.update_traces(texttemplate="£%{text:,.0f}", textposition="outside")
    fig_seg_bar.update_layout(
        template="plotly_white",
        height=450,
        margin=dict(t=40, b=40, l=40, r=20),
    )
    st.plotly_chart(fig_seg_bar, use_container_width=True)

with col_b:
    fig_seg_tree = px.treemap(
        segments,
        path=["Segment"],
        values="Customers",
        color="AvgMonetary",
        color_continuous_scale="RdYlGn",
        title="Segment Size and Avg Spend",
        labels={"AvgMonetary": "Avg £/customer"},
    )
    fig_seg_tree.update_traces(textinfo="label+value")
    fig_seg_tree.update_layout(
        height=450, margin=dict(t=40, b=20, l=20, r=20)
    )
    st.plotly_chart(fig_seg_tree, use_container_width=True)

st.divider()


# ---------------------- customer lookup ----------------------

st.subheader("Customer lookup")
st.markdown(
    "Pick a customer to see their RFM profile, segment-specific "
    "recommendations, and purchase history."
)

# Build a friendly label for the dropdown: CustomerID + segment
rfm_sorted = rfm.sort_values("Monetary", ascending=False).copy()
rfm_sorted["Label"] = rfm_sorted.apply(
    lambda r: f"Customer {int(r['CustomerID'])} — {r['Segment']} "
              f"(£{r['Monetary']:,.0f})",
    axis=1,
)

# Default to a Champion if any exist, otherwise the top spender
default_idx = 0
champions = rfm_sorted[rfm_sorted["Segment"] == "Champions"]
if len(champions) > 0:
    # Index in the sorted dataframe of the first Champion
    default_idx = rfm_sorted.index.get_loc(champions.index[0])

selected_label = st.selectbox(
    "Search by Customer ID or scroll through the list "
    "(sorted by total spend, highest first)",
    options=rfm_sorted["Label"].tolist(),
    index=default_idx,
)

# Extract the customer ID from the selected label
selected_customer_id = int(selected_label.split(" — ")[0].replace("Customer ", ""))

# Fetch that customer's RFM row
cust_rfm = rfm[rfm["CustomerID"] == selected_customer_id].iloc[0]

# ---------------------- selected customer profile ----------------------

st.markdown(f"### Profile: Customer {selected_customer_id}")

# Segment header with recommendation
segment_name = cust_rfm["Segment"]
recommendation = SEGMENT_RECOMMENDATIONS.get(
    segment_name, "No specific recommendation for this segment."
)

# Use a styled info box for the segment + recommendation
st.info(f"**Segment: {segment_name}** \n\n{recommendation}")

# RFM scores as metric cards
score_col1, score_col2, score_col3, score_col4 = st.columns(4)
score_col1.metric(
    "Recency",
    f"{int(cust_rfm['Recency'])} days",
    help="Days since last purchase",
)
score_col2.metric(
    "Frequency",
    f"{int(cust_rfm['Frequency'])} orders",
    help="Number of distinct orders",
)
score_col3.metric(
    "Monetary",
    f"£{cust_rfm['Monetary']:,.2f}",
    help="Total net revenue",
)
score_col4.metric(
    "RFM Score",
    f"R{int(cust_rfm['R_Score'])} F{int(cust_rfm['F_Score'])} M{int(cust_rfm['M_Score'])}",
    help="Quintile scores (5 = best)",
)

# ---------------------- per-customer details ----------------------

df = get_clean_data()
cust_data = df[df["CustomerID"] == selected_customer_id].copy()

if len(cust_data) == 0:
    st.warning("No transaction records found for this customer in the cleaned data.")
    st.stop()

cust_sales = cust_data[~cust_data["IsReturn"]]
cust_returns = cust_data[cust_data["IsReturn"]]

# Financial summary block
fin_col1, fin_col2, fin_col3, fin_col4 = st.columns(4)

total_sales = cust_sales["Revenue"].sum()
total_returns = -cust_returns["Revenue"].sum() if len(cust_returns) else 0.0
net_spend = cust_data["Revenue"].sum()
return_rate = (total_returns / total_sales * 100) if total_sales > 0 else 0.0
n_orders = cust_sales["InvoiceNo"].nunique()
avg_order = total_sales / n_orders if n_orders > 0 else 0.0
first_purchase = cust_data["InvoiceDate"].min()
last_purchase = cust_data["InvoiceDate"].max()
country = (
    cust_data["Country"].mode().iloc[0]
    if len(cust_data["Country"].mode()) > 0
    else "Unknown"
)

fin_col1.metric("Country", country)
fin_col2.metric("Total Orders", f"{n_orders:,}")
fin_col3.metric("Avg Order Value", f"£{avg_order:,.2f}")
fin_col4.metric("Return Rate", f"{return_rate:.1f}%")

date_col1, date_col2 = st.columns(2)
date_col1.markdown(
    f"**First purchase:** {first_purchase.strftime('%d %b %Y')}"
)
date_col2.markdown(
    f"**Last purchase:** {last_purchase.strftime('%d %b %Y')}"
)

st.divider()


# ---------------------- top products + categories for this customer ----------------------

st.markdown("#### What this customer buys")

# Top products
cust_products = (
    cust_sales[cust_sales["IsProduct"]]
    .groupby("Description")
    .agg(Spend=("Revenue", "sum"), Units=("Quantity", "sum"))
    .reset_index()
    .sort_values("Spend", ascending=False)
    .head(10)
)

# Category breakdown
if "Category" in cust_sales.columns:
    cust_categories = (
        cust_sales[cust_sales["IsProduct"]]
        .groupby("Category")
        .agg(Spend=("Revenue", "sum"))
        .reset_index()
        .sort_values("Spend", ascending=False)
    )
else:
    cust_categories = None

prod_col, cat_col = st.columns(2)

with prod_col:
    if len(cust_products) > 0:
        cust_products_chart = cust_products.copy()
        cust_products_chart["ShortName"] = (
            cust_products_chart["Description"].str[:35] + "..."
        )
        cust_products_chart = cust_products_chart.sort_values(
            "Spend", ascending=True
        )
        fig_p = px.bar(
            cust_products_chart,
            x="Spend",
            y="ShortName",
            orientation="h",
            text="Spend",
            color="Spend",
            color_continuous_scale="Blues",
            title="Top 10 products purchased",
            hover_data={"Description": True, "ShortName": False, "Units": True},
        )
        fig_p.update_traces(texttemplate="£%{text:,.0f}", textposition="outside")
        fig_p.update_layout(
            template="plotly_white",
            height=420,
            showlegend=False,
            coloraxis_showscale=False,
            margin=dict(t=40, b=40, l=40, r=20),
        )
        st.plotly_chart(fig_p, use_container_width=True)
    else:
        st.info("No product-level purchases recorded for this customer.")

with cat_col:
    if cust_categories is not None and len(cust_categories) > 0:
        fig_c = px.pie(
            cust_categories,
            values="Spend",
            names="Category",
            title="Spend by category",
            hole=0.4,
        )
        fig_c.update_layout(
            height=420, margin=dict(t=40, b=20, l=20, r=20)
        )
        st.plotly_chart(fig_c, use_container_width=True)
    else:
        st.info("No category data available.")

st.divider()


# ---------------------- order timeline ----------------------

st.markdown("#### Order history over time")

orders = (
    cust_sales.groupby(cust_sales["InvoiceDate"].dt.date)
    .agg(Spend=("Revenue", "sum"), Items=("Quantity", "sum"))
    .reset_index()
    .rename(columns={"InvoiceDate": "Date"})
)

if len(orders) > 0:
    fig_timeline = go.Figure()
    fig_timeline.add_trace(
        go.Scatter(
            x=orders["Date"],
            y=orders["Spend"],
            mode="lines+markers",
            line=dict(color="#2E86AB", width=2),
            marker=dict(size=8),
            name="Spend (£)",
        )
    )
    fig_timeline.update_layout(
        template="plotly_white",
        height=350,
        xaxis_title="Date",
        yaxis_title="Spend per day (£)",
        margin=dict(t=20, b=40, l=40, r=20),
    )
    st.plotly_chart(fig_timeline, use_container_width=True)
else:
    st.info("No purchase history to display.")


# ---------------------- footer ----------------------

st.caption(
    "Tip: customers with returns rates above 100% in the data likely "
    "returned items purchased before the dataset window (Dec 2010)."
)