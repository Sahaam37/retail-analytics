# Retail Analytics — UK Online Retail Dataset

An end-to-end exploratory data analysis project on the UK Online Retail dataset (Dec 2010 – Dec 2011), with an interactive Streamlit dashboard.

> 🌐 **Live dashboard:** [sahaam-uk-retail-analytics.streamlit.app](https://sahaam-uk-retail-analytics.streamlit.app/)
> 
> *Hosted on Streamlit Community Cloud — may take ~30 seconds to wake from sleep if no one has visited recently.*

---

![Dashboard Overview](dashboard-overview.png)

*Page 1: business overview with KPIs, revenue trends, geography, products, and categories.*

![Customer Analysis](dashboard-customer.png)

*Page 2: customer lookup with RFM segments and per-customer profiles.*

---

## What's in this project

- **Five Jupyter notebooks** walking through data quality, cleaning, revenue analysis, RFM customer segmentation, and product category analysis
- **An interactive two-page Streamlit dashboard** with KPI overview, geographic and product views, RFM segment analysis, and a per-customer profile lookup with personalised recommendations
- **A `data/` folder** of saved intermediate outputs (parquet/json) that power the dashboard so it loads instantly

## Highlights and findings

- **£8.28M net revenue** across 4,370 customers and 38 countries over one calendar year
- **Strong Q4 seasonality**: November is the peak month (~3.5× a typical month) driven by Christmas demand
- **4.20% return rate** overall — within normal range for online gift retail
- **Two data quality wins worth noting**:
  - Identified and excluded three bulk-quantity self-cancelling pairs (~£246K of inflated revenue from employee data-entry corrections)
  - Flagged non-product line items (POSTAGE, Manual adjustments, Discount, etc.) so product-level analyses are accurate

## Project structure
retail-analytics/
├── app/
│   ├── streamlit_app.py            # Dashboard page 1 (Overview)
│   ├── pages/
│   │   └── 2_Customer_Analysis.py  # Dashboard page 2 (Customer lookup)
│   └── utils.py                    # Shared helpers
├── notebooks/
│   ├── 01_data_quality.ipynb       # Inspect raw data and flag issues
│   ├── 02_cleaning.ipynb           # Filter, flag, derive — produces cleaned dataset
│   ├── 03_revenue_analysis.ipynb   # Trends, geography, products, AOV
│   ├── 04_rfm_analysis.ipynb       # Customer segmentation
│   └── 05_product_categories.ipynb # Returns deep-dive + categorisation
├── data/                           # Saved analysis outputs (parquet/json)
├── requirements.txt                # Python dependencies
└── .streamlit/config.toml          # Streamlit theme config
## Running locally

```bash
# 1. Clone the repo
git clone https://github.com/Sahaam37/retail-analytics.git
cd retail-analytics

# 2. Install dependencies
pip install -r requirements.txt

# 3. Download the dataset
# Get "Online Retail.xlsx" from
# https://archive.ics.uci.edu/dataset/352/online+retail
# and place it as `online_retail.xlsx` in the project root

# 4. Run the notebooks in order (01 → 02 → 03 → 04 → 05)
#    This produces the parquet files in `data/`

# 5. Launch the dashboard
cd app
streamlit run streamlit_app.py
```

## Tech stack

- **Python 3.12** with pandas for data manipulation
- **Jupyter notebooks** for exploratory analysis
- **Plotly** for interactive charts
- **Streamlit** for the dashboard
- **Parquet** for fast intermediate data storage

## Data source

UCI Machine Learning Repository — [Online Retail dataset](https://archive.ics.uci.edu/dataset/352/online+retail)

## Notes

This project was built as a portfolio piece. It uses AI assistance (Claude) for code scaffolding, debugging, and analytical sounding-board — common practice in modern analytics work. Decisions about analysis approach, data quality choices, and business interpretation are mine.
