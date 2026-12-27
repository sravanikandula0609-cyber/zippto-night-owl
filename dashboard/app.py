from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

# The dashboard uses the small summary saved from the notebook.
ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "outputs" / "dashboard_data.csv"

st.set_page_config(page_title="Zippto Night Owl", layout="wide")

# One colour for each city, so the same city looks the same in every chart.
CITY_COLOURS = {
    "Bengaluru": "#6C3CE9",
    "Gurugram": "#00A6A6",
    "Hyderabad": "#F97316",
    "Mumbai": "#2563EB",
}

# Night is dark purple and day is amber in every chart.
PERIOD_COLOURS = {"Night": "#312E81", "Day": "#F59E0B"}

GROUP_COLOURS = {"free_delivery": "#EC4899", "control": "#64748B"}
GROUP_NAMES = {"free_delivery": "Free delivery", "control": "Control"}


def clean_chart(fig, height=360):
    """Keep every chart simple: white background and no extra grid lines."""
    fig.update_layout(
        height=height,
        margin=dict(l=20, r=20, t=55, b=20),
        paper_bgcolor="white",
        plot_bgcolor="white",
        legend_title_text="",
        title_font=dict(size=19, color="#172554"),
        font=dict(color="#334155"),
    )
    fig.update_xaxes(showgrid=False)
    fig.update_yaxes(gridcolor="#E2E8F0")
    return fig


@st.cache_data
def load_data():
    data = pd.read_csv(DATA_FILE, parse_dates=["week_start"])
    data["week"] = data["week_start"].dt.strftime("%Y-%m-%d")
    return data


data=load_data()
# Make the filter bar light and easy to read.
st.markdown(
    """
    <style>
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #EEF2FF, #F8FAFC);
        border-right: 2px solid #C7D2FE;
    }
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] p {
        color: #172554 !important;
        font-weight: 600;
    }
    section[data-testid="stSidebar"] div[data-baseweb="select"] > div {
        background-color: white;
        border-radius: 12px;
        border: 1px solid #A5B4FC;
        box-shadow: 0 2px 8px rgba(99, 102, 241, 0.12);
    }
.stMultiSelect [data-baseweb="tag"],
    [data-testid="stMultiSelectTagsContainer"] [data-tag] {
        background-color: #E0E7FF !important;
        color: #312E81 !important;
        border-radius: 12px;
    }
    .stMultiSelect [data-baseweb="tag"] *,
    [data-testid="stMultiSelectTagsContainer"] [data-tag] * {
        color: #312E81 !important;
        fill: #312E81 !important;
    }
    section[data-testid="stSidebar"] [data-testid="stButtonGroup"] button {
        background-color: #E5E7EB !important;
        color: #374151 !important;
        border: 1px solid #D1D5DB !important;
        border-radius: 999px !important;
        font-weight: 600 !important;
    }
    section[data-testid="stSidebar"] [data-testid="stButtonGroup"] button[aria-pressed="true"],
    section[data-testid="stSidebar"] [data-testid="stButtonGroup"] button[aria-checked="true"],
    section[data-testid="stSidebar"] button[kind="pillsActive"] {
        background-color: #6D28D9 !important;
        color: white !important;
        border-color: #6D28D9 !important;
    }
    section[data-testid="stSidebar"] [data-testid="stButtonGroup"] button[aria-pressed="true"] *,
    section[data-testid="stSidebar"] button[kind="pillsActive"] * {
        color: white !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("Zippto Night Owl")
st.caption(
    "Are late-night orders making or losing money? "
    "Use the filters to check city, hour band, week and experiment group."
)

# Show the main answer first, before the detailed charts.
answer_left, answer_right = st.columns(2)
with answer_left:
    st.markdown(
        """
        <div style="background:#DC2626;border-radius:16px;padding:20px;color:white">
          <div style="font-size:15px;font-weight:600">NIGHT ORDERS LOSE MONEY</div>
          <div style="font-size:38px;font-weight:800">-Rs 24.36 / order</div>
          <div>After fixed store cost</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with answer_right:
    st.markdown(
        """
        <div style="background:#059669;border-radius:16px;padding:20px;color:white">
          <div style="font-size:15px;font-weight:600">DAY ORDERS MAKE MONEY</div>
          <div style="font-size:38px;font-weight:800">+Rs 94.88 / order</div>
          <div>Day margin per order</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
st.write("")

st.sidebar.header("Filters")
st.sidebar.caption("Selected = purple. Not selected = grey.")

cities = sorted(data["city_clean"].unique())
selected_cities = st.sidebar.pills(
    "City", cities, default=cities, selection_mode="multi"
)

hour_bands = ["00-04", "04-08", "08-12", "12-16", "16-20", "20-24"]
selected_hours = st.sidebar.pills(
    "Hour band", hour_bands, default=hour_bands, selection_mode="multi"
)

weeks = sorted(data["week"].unique())
selected_weeks = st.sidebar.pills(
    "Week starting", weeks, default=weeks, selection_mode="multi"
)

groups = sorted(data["experiment_group"].unique())
selected_groups = st.sidebar.pills(
    "Experiment group", groups, default=groups, selection_mode="multi"
)

periods = ["Night", "Day"]
selected_periods = st.sidebar.pills(
    "Night or day", periods, default=periods, selection_mode="multi"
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

kpi_tiles = [
    ("ORDERS", f"{total_orders:,}", "#2563EB"),
    ("AOV", f"Rs {aov:,.2f}", "#7C3AED"),
    ("NET GMV", f"Rs {total_net_gmv / 10000000:.2f} crore", "#059669"),
    (
        "MARGIN / ORDER*",
        f"Rs {margin_per_order:,.2f}",
        "#EA580C",
    ),
    ("ON-TIME", f"{on_time_pct:.2f}%", "#0891B2"),
]

for column, (label, value, colour) in zip(st.columns(5), kpi_tiles):
    with column:
        st.markdown(
            f"""
            <div style="background:{colour};border-radius:14px;
                        padding:16px 12px;color:white;min-height:104px">
              <div style="font-size:13px;font-weight:700">{label}</div>
              <div style="font-size:25px;font-weight:800;margin-top:8px">
                {value}
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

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
    color_discrete_map=PERIOD_COLOURS,
    markers=True,
    title="Orders by week: night vs day",
    labels={"week_start": "Week starting", "orders": "Orders", "period": ""},
)
fig_weekly.update_traces(line=dict(width=4), marker=dict(size=9))
st.plotly_chart(clean_chart(fig_weekly), width="stretch")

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
    color="city_clean",
    color_discrete_map=CITY_COLOURS,
    text_auto=".2f",
    title="Margin per order by city (before fixed store cost)",
    labels={
        "city_clean": "City",
        "margin_per_order": "Rs per order",
    },
)
fig_city.update_layout(showlegend=False)
fig_city.update_traces(textposition="outside")
st.plotly_chart(clean_chart(fig_city), width="stretch")

# Hour-band graph: one line for night and one line for day.
hourly = (
    filtered.groupby(["hour_band", "period"], as_index=False)["orders"]
    .sum()
)
hourly["hour_band"] = pd.Categorical(
    hourly["hour_band"], categories=hour_bands, ordered=True
)
hourly = hourly.sort_values(["hour_band", "period"])
fig_hour = px.line(
    hourly,
    x="hour_band",
    y="orders",
    color="period",
    color_discrete_map=PERIOD_COLOURS,
    markers=True,
    title="Orders by hour band: night vs day",
    labels={"hour_band": "Hour band", "orders": "Orders", "period": ""},
)
fig_hour.update_traces(line=dict(width=4), marker=dict(size=9))
fig_hour.update_xaxes(
    type="category", categoryorder="array", categoryarray=hour_bands
)
st.plotly_chart(clean_chart(fig_hour), width="stretch")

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
    experiment["group_name"] = experiment["experiment_group"].map(GROUP_NAMES)

    experiment = experiment.sort_values("experiment_group", ascending=False)

    fig_experiment = px.bar(
        experiment,
        x="group_name",
        y="orders",
        color="experiment_group",
        color_discrete_map=GROUP_COLOURS,
        text="orders",
        hover_data={
            "experiment_group": False,
            "orders": ":,",
            "margin_per_order": ":.2f",
            "aov": ":.2f",
            "refund_pct": ":.2f",
        },
        labels={
            "group_name": "",
            "orders": "Night orders",
            "margin_per_order": "Margin/order before store cost (Rs)",
            "aov": "AOV (Rs)",
            "refund_pct": "Refund rate (%)",
        },
        title="Free delivery: orders up, margin down",
    )
    fig_experiment.update_traces(
        texttemplate="%{text:,}",
        textposition="inside",
        width=0.32,
        showlegend=False,
        )

    margin_line = px.line(
        experiment,
        x="group_name",
        y="margin_per_order",
        text="margin_per_order",
    )
    margin_line.update_traces(
        line=dict(color="#111827", width=3),
        marker=dict(color="#111827", size=10),
        texttemplate="Rs %{text:.2f}",
        textposition="top center",
        name="Margin/order",
    )
    fig_experiment.add_trace(margin_line.data[0])
    fig_experiment.data[-1].yaxis = "y2"
    fig_experiment.data[0].name = "Night orders"
    fig_experiment.data[0].showlegend = True
    fig_experiment.data[1].showlegend = False
    fig_experiment.data[-1].showlegend = True

    fig_experiment.update_layout(
        bargap=0.45,
        legend=dict(orientation="h", y=-0.18, x=0, title=None),
        margin=dict(l=20, r=20, t=60, b=80),
        xaxis=dict(
            type="category",
            categoryorder="array",
            categoryarray=["Control", "Free delivery"],
        ),
        yaxis=dict(
            title="Night orders",
            range=[0, experiment["orders"].max() * 1.28],
        ),
        yaxis2=dict(
            title="Margin/order before store cost (Rs)",
            overlaying="y",
            side="right",
            range=[0, experiment["margin_per_order"].max() * 1.45],
            showgrid=False,
        ),
    )
st.plotly_chart(clean_chart(fig_experiment, 420), width="stretch")
st.caption("Hover on a bar for AOV and refund rate.")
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

# Donut chart shows each city's share of orders quickly.
city_orders = (
    drilldown.groupby("city_clean", as_index=False)["orders"].sum()
)
fig_city_orders = px.pie(
    city_orders,
    names="city_clean",
    values="orders",
    color="city_clean",
    color_discrete_map=CITY_COLOURS,
    hole=0.45,
    title="Share of orders by city",
)
fig_city_orders.update_traces(
    textinfo="label+percent", textfont_size=14
)
st.plotly_chart(clean_chart(fig_city_orders, 380), width="stretch")
# Stacked bars show city orders split by hour band.
hour_colours = {
    "00-04": "#312E81",
    "04-08": "#38BDF8",
    "08-12": "#22C55E",
    "12-16": "#F59E0B",
    "16-20": "#EC4899",
    "20-24": "#8B5CF6",
}
drilldown_city_colours = {
    "Bengaluru": "#7C3AED",
    "Gurugram": "#06B6D4",
    "Hyderabad": "#84CC16",
    "Mumbai": "#F43F5E",
}

hour_margin = (
    drilldown.groupby("hour_band", as_index=False)
    .agg(
        orders=("orders", "sum"),
        margin_before_store=("margin_before_store", "sum"),
    )
)
hour_margin["margin_per_order"] = (
    hour_margin["margin_before_store"] / hour_margin["orders"]
)

fig_drilldown = px.bar(
    drilldown,
    x="hour_band",
    y="orders",
    color="city_clean",
    barmode="group",
    color_discrete_map=drilldown_city_colours,
    category_orders={
        "hour_band": ["00-04", "04-08", "08-12", "12-16", "16-20", "20-24"],
        "city_clean": ["Bengaluru", "Gurugram", "Hyderabad", "Mumbai"],
    },
    hover_data={
        "period": True,
        "aov": ":.2f",
        "margin_per_order": ":.2f",
        "on_time_pct": ":.2f",
        "refund_pct": ":.2f",
    },
    labels={
        "hour_band": "Hour band",
        "orders": "Orders",
        "city_clean": "City",
        "period": "Night/Day",
        "aov": "AOV (Rs)",
        "margin_per_order": "Margin/order before store cost (Rs)",
        "on_time_pct": "On-time (%)",
        "refund_pct": "Refund rate (%)",
    },
    title="Orders by hour band and city + margin/order",
)

margin_line = px.line(
    hour_margin,
    x="hour_band",
    y="margin_per_order",
    markers=True,
    text="margin_per_order",
)
margin_line.update_traces(
    name="Margin/order before store cost",
    line=dict(color="#111827", width=3),
    marker=dict(color="#111827", size=8),
    texttemplate="%{text:.0f}",
    textposition="top center",
)
fig_drilldown.add_trace(margin_line.data[0])
fig_drilldown.data[-1].yaxis = "y2"

fig_drilldown.update_layout(
    bargap=0.25,
    bargroupgap=0.08,
    legend=dict(orientation="h", y=-0.22, x=0, title=None),
    margin=dict(l=20, r=20, t=50, b=90),
    xaxis=dict(
        type="category",
        categoryorder="array",
        categoryarray=["00-04", "04-08", "08-12", "12-16", "16-20", "20-24"],
    ),
    yaxis=dict(title="Orders"),
    yaxis2=dict(
        title="Margin/order before store cost (Rs)",
        overlaying="y",
        side="right",
        range=[0, 115],
        showgrid=False,
    ),
)
st.plotly_chart(clean_chart(fig_drilldown, 420), width="stretch")
st.caption(
    "Separate bars show city orders. Black line shows margin/order "
    "before fixed store cost. Hover for exact values."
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