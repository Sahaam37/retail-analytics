"""Shared helpers for the dashboard pages."""

import json
from pathlib import Path

import pandas as pd

# Path to the data folder relative to repo root
DATA_DIR = Path(__file__).parent.parent / "data"
CLEAN_DATA_PATH = Path(__file__).parent.parent / "online_retail_clean.parquet"


def load_kpis():
    """Load the KPI dict saved by notebook 3."""
    with open(DATA_DIR / "kpis.json") as f:
        return json.load(f)


def load_monthly_revenue():
    return pd.read_parquet(DATA_DIR / "monthly_revenue.parquet")


def load_country_revenue():
    return pd.read_parquet(DATA_DIR / "country_revenue.parquet")


def load_product_revenue():
    return pd.read_parquet(DATA_DIR / "product_revenue.parquet")


def load_category_performance():
    return pd.read_parquet(DATA_DIR / "category_performance.parquet")


def load_product_returns():
    return pd.read_parquet(DATA_DIR / "product_returns.parquet")


def load_customer_returns():
    return pd.read_parquet(DATA_DIR / "customer_returns.parquet")


def load_monthly_returns():
    return pd.read_parquet(DATA_DIR / "monthly_returns.parquet")


def load_rfm():
    return pd.read_parquet(DATA_DIR / "rfm.parquet")


def load_rfm_segments():
    return pd.read_parquet(DATA_DIR / "rfm_segments.parquet")


def load_clean_data():
    """Full cleaned transaction-level data — for customer lookup."""
    return pd.read_parquet(CLEAN_DATA_PATH)


# Segment-specific recommendations for the customer lookup page
SEGMENT_RECOMMENDATIONS = {
    'Champions': "Your most valuable customers. Recognise their loyalty: invite to VIP programmes, request reviews and referrals.",
    'Loyal Customers': "Regular high-value buyers. Offer premium product launches and loyalty rewards to deepen the relationship.",
    'Potential Loyalists': "Recent and engaged. Personalised offers and product recommendations can convert them into Champions.",
    'New Customers': "Just made their first purchase. A strong onboarding sequence and a second-purchase incentive are key.",
    'Promising': "Recent buyers with small basket sizes. Recommend complementary products to grow their order value.",
    'Need Attention': "Slipping from previously good behaviour. Send a personalised re-engagement campaign with a curated selection.",
    'At Risk': "Were valuable, now distant. Win-back offers, free shipping, or a personal email from customer success.",
    "Can't Lose Them": "High-spend customers gone quiet. Highest priority — direct outreach, possibly from a manager.",
    'About to Sleep': "Activity slowing across the board. Limited-time offer + a survey on what they'd like to see.",
    'Hibernating': "Long inactive and not previously high-value. Low-cost reactivation: email with a discount code.",
    'Lost': "Long inactive and never strong. Deprioritise — focus retention budget elsewhere.",
    'Others': "Mixed signals. Review individually if their spend is meaningful.",
}