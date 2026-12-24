from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

# The dashboard uses the small summary saved from the notebook.
ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "outputs" / "dashboard_data.csv"

st.set_page_config(page_title="Zippto Night Owl", layout="wide")


@st.cache_data
def load_data():
    data = pd.read_csv(DATA_FILE, parse_dates=["week_start"])
    data["week"] = data["week_start"].dt.strftime("%Y-%m-%d")
    return data


data = load_data()

st.title("Zippto Night Owl")
st.write(
    "Are late-night orders making or losing money? "
    "Use the filters to check city, hour band, week and experiment group."
)
st.info(
    "Main answer: night margin is -Rs 24.36 per order after fixed store cost, "
    "while day margin is +Rs 94.88 per order."
)

st.sidebar.header("Filters")

cities = sorted(data["city_clean"].unique())
selected_cities = st.sidebar.multiselect("City", cities, default=cities)

hour_bands = ["00-04", "04-08", "08-12", "12-16", "16-20", "20-24"]
selected_hours = st.sidebar.multiselect(
    "Hour band", hour_bands, default=hour_bands
)

weeks = sorted(data["week"].unique())
selected_weeks = st.sidebar.multiselect("Week starting", weeks, default=weeks)

groups = sorted(data["experiment_group"].unique())
selected_groups = st.sidebar.multiselect(
    "Experiment group", groups, default=groups
)

periods = ["Night", "Day"]
selected_periods = st.sidebar.multiselect(
    "Night or day", periods, default=periods
)

filtered = data[
    data["city_clean"].isin(selected_cities)
    & data["hour_band"].isin(selected_hours)
    & data["week"].isin(selected_weeks)
    & data["experiment_group"].isin(selected_groups)
    & data["period"].isin(selected_periods)
].copy()

if filtered.empty:
    st.warning("No data for this filter selection. Please select at least one value in each filter.")
    st.stop()

    # KPI cards for the selected filters
total_orders = int(filtered["orders"].sum())
total_gmv = filtered["gmv"].sum()
total_net_gmv = filtered["net_gmv"].sum()
aov = total_gmv / total_orders
margin_per_order = filtered["margin_before_store"].sum() / total_orders
on_time_pct = (
    filtered["on_time_orders"].sum() / filtered["orders_with_time"].sum() * 100
)
refund_pct = filtered["refunds"].sum() / total_gmv * 100

col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Orders", f"{total_orders:,}")
col2.metric("AOV", f"Rs {aov:,.2f}")
col3.metric("Net GMV", f"Rs {total_net_gmv / 10000000:.2f} crore")
col4.metric("Margin/order*", f"Rs {margin_per_order:,.2f}")
col5.metric("On-time", f"{on_time_pct:.2f}%")

st.caption(
    "*Margin/order here is before fixed night store cost. "
    f"Refund rate for this selection is {refund_pct:.2f}% of GMV."
)

# Weekly trend
weekly = (
    filtered.groupby(["week_start", "period"], as_index=False)["orders"]
    .sum()
    .sort_values("week_start")
)
fig_weekly = px.line(
    weekly,
    x="week_start",
    y="orders",
    color="period",
    markers=True,
    title="Orders by week: night vs day",
    labels={"week_start": "Week starting", "orders": "Orders", "period": ""},
)
st.plotly_chart(fig_weekly, width="stretch")

# City margin chart
city = (
    filtered.groupby("city_clean", as_index=False)
    .agg(
        orders=("orders", "sum"),
        margin_before_store=("margin_before_store", "sum"),
    )
)
city["margin_per_order"] = city["margin_before_store"] / city["orders"]
fig_city = px.bar(
    city.sort_values("margin_per_order"),
    x="city_clean",
    y="margin_per_order",
    title="Margin per order by city (before fixed store cost)",
    labels={"city_clean": "City", "margin_per_order": "Rs per order"},
)
st.plotly_chart(fig_city, width="stretch")

# Hour-band chart
hourly = (
    filtered.groupby("hour_band", as_index=False)["orders"]
    .sum()
)
hourly["hour_band"] = pd.Categorical(
    hourly["hour_band"], categories=hour_bands, ordered=True
)
hourly = hourly.sort_values("hour_band")
fig_hour = px.bar(
    hourly,
    x="hour_band",
    y="orders",
    title="Orders by hour band",
    labels={"hour_band": "Hour band", "orders": "Orders"},
)
fig_hour.update_xaxes(type="category", categoryorder="array", categoryarray=hour_bands)
st.plotly_chart(fig_hour, width="stretch")

# Experiment view for night orders in the selected filters
st.subheader("Free-delivery experiment: night orders")
night_filtered = filtered[filtered["period"] == "Night"]

if night_filtered.empty:
    st.write("Select Night in the filters to see the experiment table.")
else:
    experiment = (
        night_filtered.groupby("experiment_group", as_index=False)
        .agg(
            orders=("orders", "sum"),
            gmv=("gmv", "sum"),
            margin_before_store=("margin_before_store", "sum"),
            refunds=("refunds", "sum"),
        )
    )
    experiment["aov"] = experiment["gmv"] / experiment["orders"]
    experiment["margin_per_order"] = (
        experiment["margin_before_store"] / experiment["orders"]
    )
    experiment["refund_pct"] = experiment["refunds"] / experiment["gmv"] * 100
    experiment = experiment.rename(
        columns={
            "experiment_group": "Group",
            "orders": "Night orders",
            "aov": "AOV (Rs)",
            "margin_per_order": "Margin/order before store cost (Rs)",
            "refund_pct": "Refund rate (%)",
        }
    )
    st.dataframe(
        experiment[
            [
                "Group",
                "Night orders",
                "AOV (Rs)",
                "Margin/order before store cost (Rs)",
                "Refund rate (%)",
            ]
        ].round(2),
        width="stretch",
        hide_index=True,
    )
    st.write(
        "In the full experiment, free delivery gave 14.85% more night orders "
        "per assigned user, but margin before store cost fell by Rs 12.73 "
        "per assigned user and the lift faded to almost 0% by week 8."
    )

# Drill-down table
st.subheader("Drill-down: city and hour band")
drilldown = (
    filtered.groupby(["city_clean", "hour_band", "period"], as_index=False)
    .agg(
        orders=("orders", "sum"),
        gmv=("gmv", "sum"),
        net_gmv=("net_gmv", "sum"),
        margin_before_store=("margin_before_store", "sum"),
        on_time_orders=("on_time_orders", "sum"),
        orders_with_time=("orders_with_time", "sum"),
        refunds=("refunds", "sum"),
    )
)
drilldown["aov"] = drilldown["gmv"] / drilldown["orders"]
drilldown["margin_per_order"] = (
    drilldown["margin_before_store"] / drilldown["orders"]
)
drilldown["on_time_pct"] = (
    drilldown["on_time_orders"] / drilldown["orders_with_time"] * 100
)
drilldown["refund_pct"] = drilldown["refunds"] / drilldown["gmv"] * 100
drilldown = drilldown.rename(
    columns={
        "city_clean": "City",
        "hour_band": "Hour band",
        "period": "Night/Day",
        "orders": "Orders",
        "net_gmv": "Net GMV (Rs)",
        "aov": "AOV (Rs)",
        "margin_per_order": "Margin/order before store cost (Rs)",
        "on_time_pct": "On-time (%)",
        "refund_pct": "Refund rate (%)",
    }
)
st.dataframe(
    drilldown[
        [
            "City",
            "Hour band",
            "Night/Day",
            "Orders",
            "Net GMV (Rs)",
            "AOV (Rs)",
            "Margin/order before store cost (Rs)",
            "On-time (%)",
            "Refund rate (%)",
        ]
    ].round(2),
    width="stretch",
    hide_index=True,
)

st.download_button(
    "Download filtered data as CSV",
    filtered.to_csv(index=False).encode("utf-8"),
    file_name="zippto_filtered_dashboard_data.csv",
    mime="text/csv",
)

st.caption(
    "Method: cleaned delivered orders since 28 Sep 2026. Night is 00:00-04:00 IST. "
    "Refunds are attached to the original order. Fixed night store cost is "
    "Rs 2,300 per night-enabled store per night."
)