import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from pathlib import Path

st.set_page_config(page_title="Adidas US Sales BI Dashboard", page_icon="📊", layout="wide")

DATA_PATH = Path(__file__).parent / "data" / "Adidas US Sales Datasets.xlsx"


@st.cache_data
def load_data():
    raw = pd.read_excel(DATA_PATH, header=None)
    header_row = 0
    for i, row in raw.iterrows():
        if row.astype(str).str.contains("Retailer", case=False, na=False).any():
            header_row = i
            break

    df = pd.read_excel(DATA_PATH, skiprows=header_row)
    df = df.loc[:, ~df.columns.astype(str).str.startswith("Unnamed")]
    df.columns = [str(c).strip().replace(" ", "_") for c in df.columns]
    df = df.dropna(how="all")
    df = df.drop_duplicates()

    df["Invoice_Date"] = pd.to_datetime(df["Invoice_Date"])
    num_cols = ["Price_per_Unit", "Units_Sold", "Total_Sales", "Operating_Profit"]
    for col in num_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna(subset=num_cols)

    df["Operating_Margin_Pct"] = df["Operating_Profit"] / df["Total_Sales"] * 100
    df["Year"] = df["Invoice_Date"].dt.year
    df["Month"] = df["Invoice_Date"].dt.to_period("M").astype(str)
    df["Quarter"] = df["Year"].astype(str) + "-Q" + df["Invoice_Date"].dt.quarter.astype(str)
    return df


df = load_data()

st.title("📊 Adidas US Sales — Executive BI Dashboard")
st.caption("BIDM Section 5 · Assignment 3 · OLAP Filtering, Interactive Plotly Visuals & Automated Insights")

st.sidebar.header("🧊 OLAP Filters")
all_regions = sorted(df["Region"].unique())
all_products = sorted(df["Product"].unique())
all_methods = sorted(df["Sales_Method"].unique())
all_retailers = sorted(df["Retailer"].unique())

regions = st.sidebar.multiselect("Region", all_regions, default=all_regions)
products = st.sidebar.multiselect("Product", all_products, default=all_products)
methods = st.sidebar.multiselect("Sales Method", all_methods, default=all_methods)
retailers = st.sidebar.multiselect("Retailer", all_retailers, default=all_retailers)

min_date = df["Invoice_Date"].min().date()
max_date = df["Invoice_Date"].max().date()
date_range = st.sidebar.date_input(
    "Invoice Date Range", (min_date, max_date), min_value=min_date, max_value=max_date
)

if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = min_date, max_date

st.sidebar.markdown("---")
st.sidebar.info("Each filter above is an OLAP Slice or Dice applied live to the sales cube.")

filtered = df[
    df["Region"].isin(regions)
    & df["Product"].isin(products)
    & df["Sales_Method"].isin(methods)
    & df["Retailer"].isin(retailers)
    & (df["Invoice_Date"].dt.date >= start_date)
    & (df["Invoice_Date"].dt.date <= end_date)
]

if filtered.empty:
    st.warning("⚠️ No records match the selected filters. Please widen your selection.")
    st.stop()

total_sales = filtered["Total_Sales"].sum()
total_profit = filtered["Operating_Profit"].sum()
total_units = filtered["Units_Sold"].sum()
margin_pct = total_profit / total_sales * 100
avg_price = filtered["Price_per_Unit"].mean()

yearly = filtered.groupby("Year").agg(Sales=("Total_Sales", "sum"), Profit=("Operating_Profit", "sum"))
years = sorted(yearly.index)

if len(years) >= 2:
    cur, prev = years[-1], years[-2]
    sales_delta = (yearly.loc[cur, "Sales"] - yearly.loc[prev, "Sales"]) / yearly.loc[prev, "Sales"] * 100
    profit_delta = (yearly.loc[cur, "Profit"] - yearly.loc[prev, "Profit"]) / yearly.loc[prev, "Profit"] * 100
    margin_cur = yearly.loc[cur, "Profit"] / yearly.loc[cur, "Sales"] * 100
    margin_prev = yearly.loc[prev, "Profit"] / yearly.loc[prev, "Sales"] * 100
    margin_delta = margin_cur - margin_prev
    sales_label = f"{sales_delta:+.1f}% YoY"
    profit_label = f"{profit_delta:+.1f}% YoY"
    margin_label = f"{margin_delta:+.1f} pts YoY"
else:
    sales_label = "Single period"
    profit_label = "Single period"
    margin_label = "Single period"

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total Sales", f"${total_sales/1_000_000:,.2f}M", sales_label)
k2.metric("Operating Profit", f"${total_profit/1_000_000:,.2f}M", profit_label)
k3.metric("Operating Margin", f"{margin_pct:.1f}%", margin_label)
k4.metric("Units Sold", f"{total_units:,.0f}", f"{len(filtered):,} invoices")
k5.metric("Avg Price / Unit", f"${avg_price:,.2f}", "Target ≥ $40.00")

region_stats = filtered.groupby("Region", as_index=False).agg(
    Sales=("Total_Sales", "sum"), Profit=("Operating_Profit", "sum")
)
region_stats["Margin"] = region_stats["Profit"] / region_stats["Sales"] * 100

top_region = region_stats.sort_values("Sales", ascending=False).iloc[0]
weak_region = region_stats.sort_values("Margin").iloc[0]
top_product = filtered.groupby("Product")["Total_Sales"].sum().idxmax()
best_method = filtered.groupby("Sales_Method")["Operating_Profit"].sum().idxmax()
top_retailer = filtered.groupby("Retailer")["Total_Sales"].sum().idxmax()

if margin_pct < 30:
    st.error(
        f"🚨 Action Needed: Operating margin is {margin_pct:.1f}%, below the 30% floor. "
        f"{weak_region['Region']} is the weakest region at {weak_region['Margin']:.1f}%."
    )
elif margin_pct < 38:
    st.warning(
        f"⚠️ Watch Closely: Operating margin is {margin_pct:.1f}%, under the 38% target. "
        f"Review pricing and discounting in {weak_region['Region']} ({weak_region['Margin']:.1f}%)."
    )
else:
    st.success(
        f"✅ Healthy Profitability: Operating margin is {margin_pct:.1f}%, above the 38% target. "
        f"Lowest region is still {weak_region['Region']} at {weak_region['Margin']:.1f}%."
    )

st.info(
    f"🏆 Top Performer: {top_region['Region']} leads with ${top_region['Sales']/1_000_000:,.2f}M "
    f"({top_region['Sales']/total_sales*100:.1f}% share) · Best product: {top_product} · "
    f"Most profitable channel: {best_method} · Largest retailer: {top_retailer}."
)

tab1, tab2, tab3, tab4 = st.tabs(
    ["📈 Performance Overview", "🎯 Mix & Relationship", "🏆 Region Scorecard", "🔍 Transaction Explorer"]
)

with tab1:
    c1, c2 = st.columns(2)
    with c1:
        prod = filtered.groupby("Product", as_index=False).agg(
            Sales=("Total_Sales", "sum"), Profit=("Operating_Profit", "sum")
        ).sort_values("Sales")
        prod["Margin"] = prod["Profit"] / prod["Sales"] * 100
        fig_bar = px.bar(
            prod,
            x="Sales",
            y="Product",
            orientation="h",
            color="Margin",
            color_continuous_scale="Tealgrn",
            text_auto=".2s",
            template="plotly_dark",
            title="Revenue by Product (Color = Operating Margin %)",
            labels={"Sales": "Total Sales (USD)", "Margin": "Margin %"},
        )
        fig_bar.update_layout(height=430)
        st.plotly_chart(fig_bar, use_container_width=True)

    with c2:
        reg = filtered.groupby("Region", as_index=False).agg(
            Sales=("Total_Sales", "sum"), Profit=("Operating_Profit", "sum")
        ).sort_values("Sales")
        reg["Margin"] = reg["Profit"] / reg["Sales"] * 100
        fig_reg = px.bar(
            reg,
            x="Sales",
            y="Region",
            orientation="h",
            color="Margin",
            color_continuous_scale="Blues",
            text_auto=".2s",
            template="plotly_dark",
            title="Revenue by Region (Color = Operating Margin %)",
            labels={"Sales": "Total Sales (USD)", "Margin": "Margin %"},
        )
        fig_reg.update_layout(height=430)
        st.plotly_chart(fig_reg, use_container_width=True)

    monthly = filtered.groupby("Month", as_index=False).agg(
        Sales=("Total_Sales", "sum"), Profit=("Operating_Profit", "sum")
    ).sort_values("Month")
    monthly["Margin"] = monthly["Profit"] / monthly["Sales"] * 100

    fig_dual = make_subplots(specs=[[{"secondary_y": True}]])
    fig_dual.add_trace(
        go.Bar(x=monthly["Month"], y=monthly["Sales"], name="Total Sales", marker_color="#3b82f6"),
        secondary_y=False,
    )
    fig_dual.add_trace(
        go.Scatter(
            x=monthly["Month"],
            y=monthly["Margin"],
            name="Operating Margin %",
            mode="lines+markers",
            line=dict(color="#10b981", width=3),
        ),
        secondary_y=True,
    )
    fig_dual.update_layout(
        template="plotly_dark",
        title="Monthly Sales vs Operating Margin % (Roll-Up: Daily → Monthly)",
        height=430,
        hovermode="x unified",
    )
    fig_dual.update_yaxes(title_text="Total Sales (USD)", secondary_y=False)
    fig_dual.update_yaxes(title_text="Operating Margin %", secondary_y=True)
    st.plotly_chart(fig_dual, use_container_width=True)

with tab2:
    c3, c4 = st.columns(2)
    with c3:
        method = filtered.groupby("Sales_Method", as_index=False)["Total_Sales"].sum()
        fig_donut = px.pie(
            method,
            names="Sales_Method",
            values="Total_Sales",
            hole=0.55,
            template="plotly_dark",
            title="Channel Mix by Sales Method",
            color_discrete_sequence=px.colors.sequential.Teal,
        )
        fig_donut.update_traces(textinfo="percent+label")
        fig_donut.update_layout(height=430)
        st.plotly_chart(fig_donut, use_container_width=True)

    with c4:
        sun = filtered.groupby(["Region", "Sales_Method", "Product"], as_index=False)["Total_Sales"].sum()
        fig_sun = px.sunburst(
            sun,
            path=["Region", "Sales_Method", "Product"],
            values="Total_Sales",
            template="plotly_dark",
            title="Drill-Down: Region → Sales Method → Product",
            color="Total_Sales",
            color_continuous_scale="Blues",
        )
        fig_sun.update_layout(height=430)
        st.plotly_chart(fig_sun, use_container_width=True)

    state = filtered.groupby(["State", "Region"], as_index=False).agg(
        Units=("Units_Sold", "sum"), Sales=("Total_Sales", "sum"), Profit=("Operating_Profit", "sum")
    )
    fig_scatter = px.scatter(
        state,
        x="Units",
        y="Sales",
        size="Profit",
        color="Region",
        hover_name="State",
        trendline="ols",
        template="plotly_dark",
        title="Units Sold vs Total Sales by State (Bubble = Operating Profit)",
        labels={"Units": "Units Sold", "Sales": "Total Sales (USD)"},
        size_max=45,
    )
    fig_scatter.update_layout(height=470)
    st.plotly_chart(fig_scatter, use_container_width=True)

with tab3:
    monthly_region = filtered.groupby(["Region", "Month"], as_index=False)["Total_Sales"].sum().sort_values("Month")
    trend = monthly_region.groupby("Region")["Total_Sales"].apply(list).reset_index(name="Monthly_Trend")

    score = filtered.groupby("Region", as_index=False).agg(
        Total_Sales=("Total_Sales", "sum"),
        Operating_Profit=("Operating_Profit", "sum"),
        Units_Sold=("Units_Sold", "sum"),
        Avg_Price=("Price_per_Unit", "mean"),
    )
    score["Margin_Pct"] = score["Operating_Profit"] / score["Total_Sales"] * 100
    score = score.merge(trend, on="Region").sort_values("Total_Sales", ascending=False)

    st.subheader("Executive Region Scorecard")
    st.dataframe(
        score,
        hide_index=True,
        use_container_width=True,
        column_config={
            "Region": st.column_config.TextColumn("Region"),
            "Total_Sales": st.column_config.ProgressColumn(
                "Total Sales (USD)", format="$%.0f", min_value=0, max_value=float(score["Total_Sales"].max())
            ),
            "Operating_Profit": st.column_config.NumberColumn("Operating Profit", format="$%.0f"),
            "Units_Sold": st.column_config.NumberColumn("Units Sold", format="%d"),
            "Avg_Price": st.column_config.NumberColumn("Avg Price", format="$%.2f"),
            "Margin_Pct": st.column_config.NumberColumn("Margin %", format="%.1f%%"),
            "Monthly_Trend": st.column_config.LineChartColumn("Sales Trend"),
        },
    )

    st.subheader("Retailer Performance")
    retailer_stats = filtered.groupby("Retailer", as_index=False).agg(
        Total_Sales=("Total_Sales", "sum"), Operating_Profit=("Operating_Profit", "sum"), Units_Sold=("Units_Sold", "sum")
    )
    retailer_stats["Margin_Pct"] = retailer_stats["Operating_Profit"] / retailer_stats["Total_Sales"] * 100
    retailer_stats = retailer_stats.sort_values("Total_Sales", ascending=False)

    st.dataframe(
        retailer_stats,
        hide_index=True,
        use_container_width=True,
        column_config={
            "Total_Sales": st.column_config.ProgressColumn(
                "Total Sales (USD)",
                format="$%.0f",
                min_value=0,
                max_value=float(retailer_stats["Total_Sales"].max()),
            ),
            "Operating_Profit": st.column_config.NumberColumn("Operating Profit", format="$%.0f"),
            "Units_Sold": st.column_config.NumberColumn("Units Sold", format="%d"),
            "Margin_Pct": st.column_config.NumberColumn("Margin %", format="%.1f%%"),
        },
    )

with tab4:
    st.subheader("Raw Transaction Explorer (ROLAP Drill-Down)")
    show_cols = [
        "Invoice_Date",
        "Retailer",
        "Region",
        "State",
        "City",
        "Product",
        "Sales_Method",
        "Price_per_Unit",
        "Units_Sold",
        "Total_Sales",
        "Operating_Profit",
        "Operating_Margin_Pct",
    ]
    explorer = filtered[show_cols].sort_values("Invoice_Date", ascending=False)
    st.dataframe(explorer, hide_index=True, use_container_width=True, height=430)

    st.download_button(
        label="⬇️ Download Filtered Data as CSV",
        data=explorer.to_csv(index=False).encode("utf-8"),
        file_name="adidas_filtered_sales.csv",
        mime="text/csv",
    )
    st.caption(f"Showing {len(explorer):,} of {len(df):,} total transactions after OLAP filtering.")