import altair as alt
import pandas as pd
import streamlit as st


DATA_PATH = "powerconsumption.csv"
ZONE_COLUMNS = [
    "PowerConsumption_Zone1",
    "PowerConsumption_Zone2",
    "PowerConsumption_Zone3",
]
MONTH_ORDER = [
    "January",
    "February",
    "March",
    "April",
    "May",
    "June",
    "July",
    "August",
    "September",
    "October",
    "November",
    "December",
]


st.set_page_config(
    page_title="Electricity consumption",
    page_icon=":material/bolt:",
    layout="wide",
)


@st.cache_data
def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH, parse_dates=["Datetime"])
    df["Date"] = df["Datetime"].dt.normalize()
    df["Month"] = df["Datetime"].dt.month_name()
    df["Hour"] = df["Datetime"].dt.hour
    df["Day"] = df["Datetime"].dt.day_name()
    df["Total"] = df[ZONE_COLUMNS].sum(axis=1)
    return df


df = load_data()

st.title("Electricity consumption")
st.caption("Ten-minute readings across three power zones")

with st.sidebar:
    st.header("Filters")
    date_bounds = (df["Datetime"].min().date(), df["Datetime"].max().date())
    date_range = st.date_input(
        "Date range",
        value=date_bounds,
        min_value=date_bounds[0],
        max_value=date_bounds[1],
    )
    selected_zones = st.pills(
        "Power zones",
        ZONE_COLUMNS,
        selection_mode="multi",
        default=ZONE_COLUMNS,
        key="zone_filter",
    )

if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date = end_date = date_bounds[0]

filtered = df[
    df["Datetime"].dt.normalize().between(
        pd.Timestamp(start_date),
        pd.Timestamp(end_date),
    )
].copy()

if not selected_zones:
    st.info("Select at least one power zone to update the dashboard.")
    st.stop()

zone_names = [column.replace("PowerConsumption_", "") for column in selected_zones]
filtered["SelectedTotal"] = filtered[selected_zones].sum(axis=1)

total_consumption = filtered["SelectedTotal"].sum()
average_hour = filtered.groupby("Hour", as_index=False)["SelectedTotal"].mean()
peak_hour = (
    int(average_hour.loc[average_hour["SelectedTotal"].idxmax(), "Hour"])
    if not average_hour.empty
    else 0
)

kpi_cols = st.columns(4)
kpi_cols[0].metric(
    "Total consumption",
    f"{total_consumption / 1_000_000:.2f}M kWh",
    border=True,
)
kpi_cols[1].metric("Average temperature", f"{filtered['Temperature'].mean():.1f} C", border=True)
kpi_cols[2].metric("Average humidity", f"{filtered['Humidity'].mean():.1f}%", border=True)
kpi_cols[3].metric("Peak hour", f"{peak_hour:02d}:00", border=True)

st.subheader("Consumption by month")
month_chart = (
    alt.Chart(
        filtered.assign(
            Month=pd.Categorical(filtered["Month"], MONTH_ORDER, ordered=True)
        )
        .groupby("Month", observed=True)["SelectedTotal"]
        .sum()
        .reset_index()
        .sort_values("Month")
    )
    .mark_line(point=True, color="#4cc9f0")
    .encode(
        x=alt.X("Month:N", sort=MONTH_ORDER, title="Month"),
        y=alt.Y(
            "SelectedTotal:Q",
            title="Consumption (kWh)",
            axis=alt.Axis(format="~s"),
        ),
        tooltip=[
            alt.Tooltip("Month:N"),
            alt.Tooltip("SelectedTotal:Q", format=",.0f", title="Consumption"),
        ],
    )
)
st.altair_chart(month_chart, width="stretch", alt="Monthly power consumption trend")

left, right = st.columns(2)

with left:
    st.subheader("Hourly consumption")
    hourly_chart = (
        alt.Chart(average_hour)
        .mark_area(
            line={"color": "#4cc9f0"},
            color=alt.Gradient(
                gradient="linear",
                stops=[
                    alt.GradientStop(color="#4cc9f0", offset=0),
                    alt.GradientStop(color="#173f5f", offset=1),
                ],
                x1=1,
                x2=1,
                y1=1,
                y2=0,
            ),
        )
        .encode(
            x=alt.X("Hour:Q", title="Hour of day"),
            y=alt.Y(
                "SelectedTotal:Q",
                title="Average consumption (kWh)",
                axis=alt.Axis(format="~s"),
            ),
            tooltip=[
                alt.Tooltip("Hour:Q", title="Hour"),
                alt.Tooltip(
                    "SelectedTotal:Q",
                    format=",.0f",
                    title="Average consumption",
                ),
            ],
        )
    )
    st.altair_chart(hourly_chart, width="stretch", alt="Average consumption by hour of day")

with right:
    st.subheader("Monthly zone share")
    zone_share = (
        filtered.assign(
            Month=pd.Categorical(filtered["Month"], MONTH_ORDER, ordered=True)
        )
        .groupby("Month", observed=True)[selected_zones]
        .sum()
        .reset_index()
    )
    zone_share = zone_share.melt(
        id_vars="Month",
        var_name="Zone",
        value_name="Consumption",
    )
    zone_share["Share"] = zone_share["Consumption"] / zone_share.groupby("Month")[
        "Consumption"
    ].transform("sum")
    zone_share["Zone"] = zone_share["Zone"].str.replace("PowerConsumption_", "", regex=False)

    zone_chart = (
        alt.Chart(zone_share)
        .mark_area()
        .encode(
            x=alt.X("Month:N", sort=MONTH_ORDER, title="Month"),
            y=alt.Y(
                "Share:Q",
                stack="normalize",
                title="Share",
                axis=alt.Axis(format=".0%"),
            ),
            color=alt.Color(
                "Zone:N",
                title="Power zone",
                scale=alt.Scale(scheme="tableau10"),
            ),
            tooltip=[
                alt.Tooltip("Month:N"),
                alt.Tooltip("Zone:N"),
                alt.Tooltip("Share:Q", format=".1%", title="Share"),
            ],
        )
    )
    st.altair_chart(zone_chart, width="stretch", alt="Monthly share of consumption by zone")

left, right = st.columns([1.15, 0.85])

with left:
    st.subheader("Consumption by hour and weekday")
    weekday_order = [
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday",
        "Sunday",
    ]
    heatmap = (
        filtered.groupby(["Day", "Hour"], as_index=False)["SelectedTotal"]
        .mean()
        .assign(Day=lambda frame: pd.Categorical(frame["Day"], weekday_order, ordered=True))
    )
    heatmap_chart = (
        alt.Chart(heatmap)
        .mark_rect()
        .encode(
            x=alt.X("Hour:O", title="Hour of day"),
            y=alt.Y("Day:N", sort=weekday_order, title=""),
            color=alt.Color(
                "SelectedTotal:Q",
                title="Avg. kWh",
                scale=alt.Scale(scheme="blueorange"),
            ),
            tooltip=[
                alt.Tooltip("Day:N"),
                alt.Tooltip("Hour:O", title="Hour"),
                alt.Tooltip("SelectedTotal:Q", format=",.0f", title="Average"),
            ],
        )
    )
    st.altair_chart(
        heatmap_chart,
        width="stretch",
        alt="Average consumption by hour of day and weekday",
    )

with right:
    st.subheader("Humidity versus consumption")
    humidity = (
        filtered.assign(HumidityBin=(filtered["Humidity"] // 2 * 2))
        .groupby("HumidityBin", as_index=False)["SelectedTotal"]
        .mean()
        .rename(columns={"SelectedTotal": "AverageConsumption"})
    )
    humidity_chart = (
        alt.Chart(humidity)
        .mark_circle(size=60, color="#4cc9f0", opacity=0.75)
        .encode(
            x=alt.X("HumidityBin:Q", title="Humidity (%)"),
            y=alt.Y(
                "AverageConsumption:Q",
                title="Consumption (kWh)",
                axis=alt.Axis(format="~s"),
            ),
            tooltip=[
                alt.Tooltip("HumidityBin:Q", title="Humidity"),
                alt.Tooltip(
                    "AverageConsumption:Q",
                    format=",.0f",
                    title="Average consumption",
                ),
            ],
        )
    )
    st.altair_chart(
        humidity_chart,
        width="stretch",
        alt="Average power consumption by humidity",
    )

st.subheader("Monthly summary")
monthly_summary = (
    filtered.assign(
        Month=pd.Categorical(filtered["Month"], MONTH_ORDER, ordered=True)
    )
    .groupby("Month", observed=True)[selected_zones]
    .sum()
    .reset_index()
)
monthly_summary.columns = ["Month"] + zone_names
for zone_name in zone_names:
    monthly_summary[zone_name] = monthly_summary[zone_name].map(lambda value: f"{value:,.0f}")

st.dataframe(
    monthly_summary,
    hide_index=True,
    width="stretch",
    alt="Monthly power consumption totals by selected zone",
)
