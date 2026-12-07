import pandas as pd
from pathlib import Path

pd.set_option("display.width", 160)
pd.set_option("display.float_format", lambda x: f"{x:,.2f}")

DATA_PATH = Path(__file__).parent / "data" / "Adidas US Sales Datasets.xlsx"
df = pd.read_excel(DATA_PATH, skiprows=4)
df = df.loc[:, ~df.columns.astype(str).str.startswith("Unnamed")]
df.columns = [str(c).strip().replace(" ", "_") for c in df.columns]
df = df.dropna(how="all").drop_duplicates()

df["Invoice_Date"] = pd.to_datetime(df["Invoice_Date"])
df["Year"] = df["Invoice_Date"].dt.year
df["Month"] = df["Invoice_Date"].dt.to_period("M").astype(str)
df["Quarter"] = df["Year"].astype(str) + "-Q" + df["Invoice_Date"].dt.quarter.astype(str)
df["Operating_Margin_Pct"] = df["Operating_Profit"] / df["Total_Sales"] * 100

print("DATASET SHAPE:", df.shape)
print(df.head())

print("\n1. SLICE — Year = 2021 only")
slice_2021 = df[df["Year"] == 2021].pivot_table(
    values="Total_Sales", index="Region", columns="Product", aggfunc="sum"
)
print(slice_2021)

print("\n2. DICE — Region in (West, Northeast) AND Sales Method in (Online, In-store)")
dice = df[
    df["Region"].isin(["West", "Northeast"]) & df["Sales_Method"].isin(["Online", "In-store"])
]
print(dice.pivot_table(values="Total_Sales", index="Region", columns="Sales_Method", aggfunc="sum"))

print("\n3. ROLL-UP — Daily -> Quarterly -> Yearly")
print(df.groupby("Quarter")["Total_Sales"].sum())
print(df.groupby("Year")["Total_Sales"].sum())

print("\n4. DRILL-DOWN — Weakest margin region by month and product")
region_totals = df.groupby("Region")[["Operating_Profit", "Total_Sales"]].sum()
margin_by_region = region_totals["Operating_Profit"] / region_totals["Total_Sales"] * 100
weak_region = margin_by_region.idxmin()
print("Weakest margin region:", weak_region, f"{margin_by_region.min():.2f}%")

drill = df[df["Region"] == weak_region]
print(drill.groupby(["Month", "Product"])["Operating_Margin_Pct"].mean().head(20))

print("\n5. PIVOT — Rotate Region x Sales Method into Sales Method x Region")
view = df.pivot_table(values="Total_Sales", index="Region", columns="Sales_Method", aggfunc="sum")
print(view)
print(view.T)

print("\nROLAP STYLE — on-the-fly relational aggregation")
rolap_view = df.groupby("Retailer")["Total_Sales"].sum().sort_values(ascending=False)
print(rolap_view)

print("\nMOLAP STYLE — pre-computed multidimensional cube")
molap_cube = df.pivot_table(values="Total_Sales", index="Region", columns="Product", aggfunc="sum")
print(molap_cube)
print("Instant cell lookup (West x Men's Street Footwear):")
print(molap_cube.loc["West", "Men's Street Footwear"])

print("\nHOLAP STYLE — summary cube for KPIs + relational rows for drill-down")
raw_drilldown = df[(df["Region"] == "West") & (df["Product"] == "Men's Street Footwear")]
print(raw_drilldown[["Invoice_Date", "Retailer", "State", "Units_Sold", "Total_Sales", "Operating_Profit"]].head(10))
