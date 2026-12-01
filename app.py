from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Executive BI Dashboard", page_icon="📊", layout="wide")

DATA_PATH = Path(__file__).parent / "data" / "retail_sales.csv"


@st.cache_data
def load_data(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path, parse_dates=["order_date"])
    df["month"] = df["order_date"].dt.to_period("M").dt.to_timestamp()
    return df


df = load_data(DATA_PATH)

# ---------------------------------------------------------------- Sidebar
st.sidebar.header("🎛️ Filters")

min_d, max_d = df["order_date"].min().date(), df["order_date"].max().date()
date_range = st.sidebar.date_input("Date range", (min_d, max_d), min_value=min_d, max_value=max_d)
regions = st.sidebar.multiselect("Region", sorted(df["region"].unique()), default=sorted(df["region"].unique()))
categories = st.sidebar.multiselect(
    "Category", sorted(df["category"].unique()), default=sorted(df["category"].unique())
)
segments = st.sidebar.multiselect(
    "Segment", sorted(df["segment"].unique()), default=sorted(df["segment"].unique())
)

if not isinstance(date_range, tuple) or len(date_range) != 2:
    st.info("Please select both a start and an end date.")
    st.stop()

start, end = pd.Timestamp(date_range[0]), pd.Timestamp(date_range[1])

base_mask = df["region"].isin(regions) & df["category"].isin(categories) & df["segment"].isin(segments)
filtered = df[base_mask & df["order_date"].between(start, end)]

# Empty-state handling
if filtered.empty:
    st.title("📊 Executive BI Dashboard")
    st.warning("No data matches the selected filters. Try widening the date range or selecting more options.")
    st.stop()

# Previous period of the same length, used for KPI deltas
span = end - start
prev_start, prev_end = start - span - pd.Timedelta(days=1), start - pd.Timedelta(days=1)
previous = df[base_mask & df["order_date"].between(prev_start, prev_end)]


def kpis(d: pd.DataFrame) -> dict:
    sales, profit, orders = d["sales"].sum(), d["profit"].sum(), d["order_id"].nunique()
    return {
        "sales": sales,
        "profit": profit,
        "margin": profit / sales * 100 if sales else 0,
        "orders": orders,
        "aov": sales / orders if orders else 0,
    }


cur, prev = kpis(filtered), kpis(previous)


def delta(key: str, pct: bool = True):
    if previous.empty or not prev[key]:
        return None
    if pct:
        return f"{(cur[key] - prev[key]) / prev[key] * 100:+.1f}%"
    return f"{cur[key] - prev[key]:+.1f} pp"


# ---------------------------------------------------------------- Header + KPIs
st.title("📊 Executive BI Dashboard")
st.caption(f"Retail sales · {start:%d %b %Y} → {end:%d %b %Y} · {len(filtered):,} orders")

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Total Sales", f"${cur['sales']:,.0f}", delta("sales"))
c2.metric("Total Profit", f"${cur['profit']:,.0f}", delta("profit"))
c3.metric("Profit Margin", f"{cur['margin']:.1f}%", delta("margin", pct=False))
c4.metric("Orders", f"{cur['orders']:,}", delta("orders"))
c5.metric("Avg Order Value", f"${cur['aov']:,.0f}", delta("aov"))
st.caption("Deltas compare against the previous period of the same length (with the same filters).")

# ---------------------------------------------------------------- Insight callout
by_cat = filtered.groupby("category").agg(sales=("sales", "sum"), profit=("profit", "sum"))
by_cat["margin"] = by_cat["profit"] / by_cat["sales"] * 100
by_reg = filtered.groupby("region")["sales"].sum()
top_cat, best_margin_cat, worst_margin_cat = by_cat["sales"].idxmax(), by_cat["margin"].idxmax(), by_cat["margin"].idxmin()
top_reg = by_reg.idxmax()
disc_hi = filtered[filtered["discount"] >= 0.15]
disc_margin = disc_hi["profit"].sum() / disc_hi["sales"].sum() * 100 if not disc_hi.empty else None

insight = (
    f"**{top_cat}** leads revenue (${by_cat.loc[top_cat, 'sales']:,.0f}), and **{top_reg}** is the strongest region "
    f"({by_reg.max() / by_reg.sum() * 100:.0f}% of sales). **{best_margin_cat}** has the best margin "
    f"({by_cat.loc[best_margin_cat, 'margin']:.1f}%) while **{worst_margin_cat}** is the weakest "
    f"({by_cat.loc[worst_margin_cat, 'margin']:.1f}%)."
)
if disc_margin is not None:
    insight += f" Orders with 15%+ discounts earn only {disc_margin:.1f}% margin vs {cur['margin']:.1f}% overall."
st.success("💡 **Automated Insight:** " + insight)

# ---------------------------------------------------------------- Charts
trend = filtered.groupby("month")[["sales", "profit"]].sum().reset_index()
fig_trend = px.line(trend, x="month", y=["sales", "profit"], markers=True, title="Monthly Sales & Profit Trend")
fig_trend.update_layout(legend_title_text="", yaxis_title="USD", xaxis_title="")
st.plotly_chart(fig_trend, width="stretch")

left, right = st.columns(2)

cat_df = by_cat.reset_index().sort_values("sales", ascending=False)
fig_cat = px.bar(
    cat_df, x="category", y="sales", color="margin", color_continuous_scale="Blues",
    title="Sales by Category (colour = profit margin %)", labels={"margin": "Margin %"},
)
left.plotly_chart(fig_cat, width="stretch")

scatter = filtered.groupby(["category", "discount"]).agg(sales=("sales", "sum"), profit=("profit", "sum")).reset_index()
scatter["margin"] = scatter["profit"] / scatter["sales"] * 100
fig_sc = px.scatter(
    scatter, x="discount", y="margin", size="sales", color="category",
    title="Discount vs Profit Margin (bubble = sales)", labels={"discount": "Discount", "margin": "Margin %"},
)
fig_sc.update_xaxes(tickformat=".0%")
right.plotly_chart(fig_sc, width="stretch")

drill = filtered.groupby(["region", "category"])["sales"].sum().reset_index()
fig_tree = px.treemap(drill, path=["region", "category"], values="sales", title="Drill-down: Region → Category")
st.plotly_chart(fig_tree, width="stretch")

# ---------------------------------------------------------------- Download + data
st.download_button(
    "⬇️ Download filtered data (CSV)",
    data=filtered.drop(columns="month").to_csv(index=False).encode("utf-8"),
    file_name="filtered_sales.csv",
    mime="text/csv",
)
with st.expander("Preview filtered data"):
    st.dataframe(filtered.drop(columns="month").head(200), width="stretch")
