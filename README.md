# 📊 Executive BI Dashboard

Interactive retail sales dashboard built with **Streamlit** and **Plotly** (BIDM – Section 5, Assignment 3).

🔗 **Live app:** [https://bi-dashboard-kdkpzqmcrqdrnnun5cuh2i.streamlit.app/](https://bi-dashboard-kdkpzqmcrqdrnnun5cuh2i.streamlit.app/)

## Screenshots

<!-- Add your screenshots to a screenshots/ folder, then uncomment the lines below -->
<!--
![Dashboard overview](screenshots/overview.png)
![Filters and drill-down](screenshots/drilldown.png)
-->

## Features

- **Dataset:** `data/retail_sales.csv` (6,000 orders, 2023–2024: date, region, category, segment, quantity, discount, sales, profit), loaded via relative path and `@st.cache_data`
- **4 sidebar filters:** date range, region, category, segment (with empty-state handling)
- **5 KPI cards** with deltas vs the previous period: Sales, Profit, Margin, Orders, Avg Order Value
- **4 interactive Plotly visuals:** monthly trend, category comparison, discount-vs-margin relationship, region → category drill-down treemap
- **Automated insight callout** that updates with the filters
- **Filtered CSV download**

## Run locally

```bash
python -m venv .venv
.venv\Scripts\Activate.ps1      # Windows PowerShell  (Linux/Mac: source .venv/bin/activate)
pip install -r requirements.txt
streamlit run app.py
```

## Business recommendations

1. **Cap discounts at 10%.** Margin falls steadily from 22.0% with no discount to 14.1% at 20% off, so deep discounts give away profit.
2. **Double down on high-margin categories.** Clothing and Sports earn the best margins; shift marketing budget and shelf space toward them, while renegotiating supplier costs for low-margin Groceries and Electronics.
3. **Prepare for the holiday peak.** December is the strongest month and November is among the top three, while Sep–Oct are the weakest, so build stock early for the holidays and use promotions in Sep–Oct to smooth revenue.

## Project structure

```
app.py
data/retail_sales.csv
requirements.txt
.gitignore
.streamlit/config.toml
README.md
```

> Note: the dataset is synthetic, generated for this assignment.
