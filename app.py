import os
from datetime import date, timedelta
from functools import lru_cache

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from flask import Flask, render_template, request
from sqlalchemy import create_engine

app = Flask(__name__)
PALETTE = ["#5b5cf0", "#12b981", "#f59e0b", "#ef5d6f", "#8b5cf6"]


def inr(value):
    value = round(float(value))
    sign, digits = ("-", str(abs(value))) if value < 0 else ("", str(value))
    if len(digits) <= 3:
        return f"{sign}₹{digits}"
    groups, leading = [], digits[:-3]
    while leading:
        groups.insert(0, leading[-2:])
        leading = leading[:-2]
    return f"{sign}₹{','.join(groups)},{digits[-3:]}"


app.jinja_env.filters["inr"] = inr


@lru_cache(maxsize=1)
def demo_data():
    rng = np.random.default_rng(24)
    catalog = {
        "Electronics": ["Nova X Pro Smartphone", "AeroBook Slim Laptop", "SonicPods Pro", "PulseFit Smart Watch"],
        "Fashion": ["StreetRun Sneakers", "Classic Denim Jacket", "Everyday Backpack", "Essential Cotton Tee"],
        "Home & Kitchen": ["BrewMate Coffee Maker", "Modern Table Lamp", "CloudSoft Bedsheet", "ChefPro Cookware"],
        "Beauty": ["GlowLab Skincare Kit", "Velvet Matte Lipstick", "PureMist Perfume", "SilkCare Hair Dryer"],
    }
    regions, segments = ["North", "South", "East", "West"], ["New Customers", "Returning Customers", "VIP Customers"]
    rows, start = [], date.today() - timedelta(days=729)
    for index in range(4800):
        category = rng.choice(list(catalog))
        product = rng.choice(catalog[category])
        segment = rng.choice(segments, p=[.42, .43, .15])
        region = rng.choice(regions)
        quantity = int(rng.integers(1, 6))
        base = {"Electronics": 14500, "Fashion": 1800, "Home & Kitchen": 3200, "Beauty": 1300}[category]
        revenue = round(max(199, rng.gamma(2, base / 2) * quantity), 2)
        margin = {"Electronics": .13, "Fashion": .22, "Home & Kitchen": .17, "Beauty": .27}[category] + rng.normal(0, .08)
        rows.append({"order_id": f"ORD-{10001 + index}", "order_date": pd.Timestamp(start + timedelta(days=int(rng.integers(0, 730)))),
                     "customer_id": f"CUST-{int(rng.integers(1000, 2100))}", "segment": segment, "region": region,
                     "category": category, "product": product, "quantity": quantity, "revenue": revenue, "profit": round(revenue * margin, 2)})
    return pd.DataFrame(rows)


@lru_cache(maxsize=1)
def load_data():
    try:
        engine = create_engine(os.getenv("MYSQL_URL", "mysql+pymysql://root:password@localhost:3306/ecommerce_analytics"),
                               pool_pre_ping=True, connect_args={"connect_timeout": 3})
        frame = pd.read_sql("SELECT * FROM ecommerce_sales", engine)
        frame["order_date"] = pd.to_datetime(frame["order_date"])
        return frame, "MySQL"
    except Exception:
        return demo_data(), "Demo dataset"


def filtered_data():
    frame, source = load_data()
    categories, regions, segments = [sorted(frame[column].unique()) for column in ["category", "region", "segment"]]
    selected_category = request.args.get("category", "All categories")
    selected_region = request.args.get("region", "All regions")
    selected_segment = request.args.get("segment", "All customers")
    period = int(request.args.get("period", 12))
    cutoff = frame["order_date"].max() - pd.DateOffset(months=period)
    filtered = frame[frame["order_date"] >= cutoff].copy()
    if selected_category != "All categories":
        filtered = filtered[filtered["category"] == selected_category]
    if selected_region != "All regions":
        filtered = filtered[filtered["region"] == selected_region]
    if selected_segment != "All customers":
        filtered = filtered[filtered["segment"] == selected_segment]
    options = dict(categories=categories, regions=regions, segments=segments, category=selected_category,
                   region=selected_region, segment=selected_segment, period=period, source=source)
    return filtered, options


def chart(fig, legend=False):
    fig.update_layout(template="plotly_white", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      margin=dict(l=38, r=15, t=20, b=35), font=dict(family="Inter", color="#87909f", size=10),
                      showlegend=legend, legend=dict(orientation="h", y=-.18), hoverlabel=dict(bgcolor="#161a2b", font_color="white"),
                      xaxis=dict(gridcolor="#eef0f5", zeroline=False), yaxis=dict(gridcolor="#eef0f5", zeroline=False))
    return fig.to_json()


@app.route("/")
def dashboard():
    frame, options = filtered_data()
    revenue, profit = frame["revenue"].sum(), frame["profit"].sum()
    customers, orders = frame["customer_id"].nunique(), frame["order_id"].nunique()
    metrics = dict(revenue=inr(revenue), profit=inr(profit), customers=f"{customers:,}", orders=f"{orders:,}", margin=f"{profit/revenue*100:.1f}%")

    frame["month"] = frame["order_date"].dt.to_period("M").dt.to_timestamp()
    monthly = frame.groupby("month", as_index=False).agg(revenue=("revenue", "sum"), profit=("profit", "sum"))
    trend = go.Figure([go.Scatter(x=monthly.month, y=monthly.revenue, name="Revenue", mode="lines+markers",
                                  line=dict(color=PALETTE[0], width=3), marker=dict(size=5), fill="tozeroy", fillcolor="rgba(91,92,240,.08)"),
                       go.Scatter(x=monthly.month, y=monthly.profit, name="Profit", mode="lines",
                                  line=dict(color=PALETTE[1], width=2, dash="dot"))])
    trend.update_layout(yaxis_tickprefix="₹", hovermode="x unified")

    products = frame.groupby("product", as_index=False).agg(revenue=("revenue", "sum"), units=("quantity", "sum")).nlargest(8, "revenue").sort_values("revenue")
    product_fig = px.bar(products, x="revenue", y="product", orientation="h", color="units", color_continuous_scale=["#e9e9ff", PALETTE[0]])
    product_fig.update_layout(xaxis_tickprefix="₹", coloraxis_showscale=False)

    segments = frame.groupby("segment", as_index=False).agg(revenue=("revenue", "sum"), customers=("customer_id", "nunique"))
    segment_fig = px.pie(segments, names="segment", values="revenue", hole=.72, color_discrete_sequence=[PALETTE[0], PALETTE[1], PALETTE[2]])

    regions = frame.groupby("region", as_index=False).agg(revenue=("revenue", "sum"), profit=("profit", "sum"))
    region_fig = px.scatter(regions, x="revenue", y="profit", size="revenue", text="region", color="profit",
                            color_continuous_scale=["#ef5d6f", "#f6f7fb", "#12b981"], size_max=62)
    region_fig.update_traces(textposition="top center")
    region_fig.update_layout(xaxis_tickprefix="₹", yaxis_tickprefix="₹", coloraxis_showscale=False)

    categories = frame.groupby("category", as_index=False).agg(revenue=("revenue", "sum"), profit=("profit", "sum"))
    categories["margin"] = categories["profit"] / categories["revenue"] * 100
    profit_fig = px.bar(categories.sort_values("profit"), x="profit", y="category", orientation="h", color="margin",
                        color_continuous_scale=["#ffd7dc", PALETTE[1]])
    profit_fig.update_layout(xaxis_tickprefix="₹", coloraxis_showscale=False)

    best_product, best_region = products.iloc[-1], regions.sort_values("profit").iloc[-1]
    return render_template("analytics.html", metrics=metrics, options=options, charts=dict(trend=chart(trend, True), products=chart(product_fig),
                           segments=chart(segment_fig, True), regions=chart(region_fig), profit=chart(profit_fig)),
                           insight=dict(product=best_product["product"], region=best_region["region"], region_profit=inr(best_region["profit"])))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=3001, debug=False)
