# Adidas US Sales Dashboard (BIDM — Section 5, Assignment 3)

An interactive Business Intelligence dashboard built with Python, Pandas, Plotly, and Streamlit to analyze 9,648 Adidas US retail transactions (2020–2021).

## Live App
- **Streamlit Cloud:** 

## Dataset Overview
- **Source:** Kaggle (Adidas US Sales Datasets)
- **File Path:** `data/Adidas US Sales Datasets.xlsx`
- **Coverage:** 9,648 rows across 6 retailers, 5 US regions, 6 product categories, and 3 sales methods.
- **Loading:** Uses a relative path (`Path(__file__).parent`) with `@st.cache_data` for fast filtering.

## Key Features
- **Sidebar Filters (Slice & Dice):** Filter dynamically by Region, Product, Sales Method, Retailer, and Date Range, with empty-state handling (`st.stop()`).
- **Executive KPIs:** Tracks Total Sales, Operating Profit, Operating Margin %, Units Sold, and Average Price per Unit with YoY comparisons.
- **Interactive Charts (Plotly):**
  - Revenue & Margin by Product (Horizontal Bar)
  - Revenue & Margin by Region (Horizontal Bar)
  - Monthly Sales vs. Operating Margin % (Dual-Axis Chart)
  - Channel Mix by Sales Method (Donut Chart)
  - Hierarchy Drill-Down: Region → Sales Method → Product (Sunburst)
  - Units Sold vs. Total Sales by State (Bubble Scatter with OLS Trendline)
- **Automated Alerts & Scorecards:** Dynamic margin alerts (`if / elif / else`), regional/retailer scorecards with sparklines, and one-click CSV export.

## OLAP Script (`olap_analysis.py`)
Includes a standalone script demonstrating core OLAP operations on the dataset:
- **Slice & Dice:** Filtering by year (`2021`) and specific region/channel combinations.
- **Roll-Up & Drill-Down:** Aggregating from daily to quarterly/yearly sales, and drilling down into the lowest-margin region.
- **Pivot & Cube Views:** Rotating Region × Sales Method tables and comparing ROLAP, MOLAP, and HOLAP approaches.

Run the script via:
```bash
python olap_analysis.py

```

## How to Run Locally
```bash
git clone [https://github.com/YOUR-USERNAME/bidm-adidas-usa-dashboard.git](https://github.com/YOUR-USERNAME/bidm-adidas-usa-dashboard.git)
cd bidm-adidas-usa-dashboard
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

## Key Recommendations
1. **Protect Margins on High-Volume Items:** Monitor months where sales grow while margins dip, and avoid excessive discounting on top-selling footwear lines.
2. **Focus Expansion on High-Performing Regions:** Allocate additional marketing budget to leading regions like the West while reviewing pricing strategies in lower-margin areas.
3. **Prioritize Profitable Sales Channels:** Shift inventory and promotional focus toward the sales channels delivering the highest operating profit per unit.