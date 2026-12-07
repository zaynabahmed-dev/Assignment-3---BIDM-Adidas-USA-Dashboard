# Adidas US Sales Dashboard (BIDM — Section 5, Assignment 3)

An interactive Business Intelligence dashboard and OLAP analysis suite built with Python, Pandas, Plotly, and Streamlit to analyze Adidas US retail sales, profitability, and channel performance across 2020–2021.

## Live Links
- **Streamlit Cloud:** https://assignment-3---bidm-adidas-usa-dashboard-wsgsngpbbqmhmx5yyeveu.streamlit.app/
- **GitHub Repository:** https://github.com/zaynabahmed-dev/Assignment-3---BIDM-Adidas-USA-Dashboard

## Dataset & Preprocessing
- **Source:** Adidas US Sales Dataset (9,648 transactions across 5 US regions, 6 product categories, 6 retailers, and 3 sales channels).
- **Cleaning (`app.py`):** Strips currency symbols and percentage signs, converts dates and numeric metrics, recalculates `Operating Margin %` dynamically from aggregated totals (`SUM(Operating Profit) / SUM(Total Sales)`) to avoid ratio-averaging distortion, and fills missing values safely.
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
`python olap_analysis.py`

## How to Run Locally
`git clone https://github.com/zaynabahmed-dev/Assignment-3---BIDM-Adidas-USA-Dashboard.git`
`cd Assignment-3---BIDM-Adidas-USA-Dashboard`
`python -m venv .venv`
`.venv\Scripts\Activate.ps1`
`pip install -r requirements.txt`
`streamlit run app.py`

## Key Recommendations
1. **Expand Online & Outlet Presence:** Online and Outlet channels deliver higher operating margins than In-store retail; shifting inventory and digital marketing toward Online channels improves net profitability.
2. **Optimize Midwest Pricing & Costs:** The Midwest region lags behind the West and Northeast in both revenue and margin—reviewing discounting rules and retailer terms there can lift overall margin.
3. **Capitalize on Q3 Peak Demand:** Sales peak during Q3 (summer/back-to-school); aligning stock replenishment ahead of July maximizes high-margin unit turnover.

## Dashboard Screenshots
<img width="1920" height="872" alt="Screenshot 1" src="https://github.com/user-attachments/assets/16d5057b-6bfc-4c0c-b0f4-d06719ef18d1" />

<img width="1920" height="858" alt="Screenshot 2" src="https://github.com/user-attachments/assets/847b6b22-0174-4e97-88df-6186001cbcf0" />

<img width="1920" height="841" alt="Screenshot 3" src="https://github.com/user-attachments/assets/d99cf95b-bb0f-48ad-a534-ee1829a9604b" />

<img width="1920" height="903" alt="Screenshot  4" src="https://github.com/user-attachments/assets/31215034-da97-4cb5-895a-5446afe7222e" />

<img width="1920" height="889" alt="Screenshot 5" src="https://github.com/user-attachments/assets/64d065c6-7eed-47a2-b584-dcafc0784af1" />

<img width="1920" height="824" alt="Screenshot 6" src="https://github.com/user-attachments/assets/0df79217-06ef-40c2-a410-c2b01fc0c8d1" />

<img width="1920" height="877" alt="Screenshot 7" src="https://github.com/user-attachments/assets/5d3c87be-448a-4f31-96cc-9df0508ce376" />





