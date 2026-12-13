import streamlit as st
import fastf1
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

st.set_page_config(page_title="F1 Race Strategy Analytics", page_icon="🏁", layout="wide")
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@500;600;700;800&family=Inter:wght@400;500;600;700&display=swap');
html, body, [class*="css"] {font-family: Inter, sans-serif;}
h1,h2,h3 {font-family:'Barlow Condensed',sans-serif; letter-spacing:.3px;}
.block-container {padding-top: 1.5rem; max-width: 1500px;}
[data-testid="stMetric"] {background:#171b24; border:1px solid #303746; padding:14px; border-radius:10px;}
.hero {padding:24px 28px; border-radius:14px; background:linear-gradient(110deg,#171b24,#252b38); border-left:5px solid #e10600; margin-bottom:18px;}
.hero p {color:#c4cad4; margin-bottom:0;}
.small-note {color:#9ca6b5;font-size:.85rem;}
</style>
""", unsafe_allow_html=True)

CACHE = Path("fastf1_cache")
CACHE.mkdir(exist_ok=True)
fastf1.Cache.enable_cache(str(CACHE))

st.markdown('<div class="hero"><h1>🏁 F1 RACE STRATEGY & PERFORMANCE ANALYTICS</h1><p>Explore race pace, tire stints, pit-stop patterns and driver performance using publicly available Formula 1 timing data.</p></div>', unsafe_allow_html=True)

@st.cache_data(ttl=3600, show_spinner=False)
def get_schedule(year):
    return fastf1.get_event_schedule(year, include_testing=False)

@st.cache_data(ttl=3600, show_spinner=False)
def load_session(year, event_name, session_name):
    session = fastf1.get_session(year, event_name, session_name)
    session.load(telemetry=False, laps=True, weather=False, messages=False)
    return session.laps.reset_index(drop=True)

def fmt_time(seconds):
    if pd.isna(seconds): return "—"
    mins, secs = divmod(float(seconds), 60)
    return f"{int(mins)}:{secs:06.3f}" if mins else f"{secs:.3f}s"

with st.sidebar:
    st.header("Session selector")
    year = st.selectbox("Season", list(range(2026, 2018, -1)), index=2)
    try:
        schedule = get_schedule(year)
        events = schedule[schedule["EventFormat"] != "testing"]
        event_options = events["EventName"].dropna().tolist()
        event_name = st.selectbox("Grand Prix", event_options)
        session_name = st.selectbox("Session", ["R", "Q", "SQ", "S", "FP1", "FP2", "FP3"], index=0)
        load_clicked = st.button("Load session data", type="primary", use_container_width=True)
    except Exception as exc:
        st.error(f"Could not retrieve the {year} calendar. Check your internet connection or try another season.")
        st.caption(str(exc))
        load_clicked = False
        event_name = None
        session_name = "R"

    st.divider()
    st.caption("Data source: FastF1, which provides access to publicly available F1 timing and telemetry data.")
    st.caption("Data availability varies by season and session.")

if "laps" not in st.session_state:
    st.session_state.laps = None
    st.session_state.session_label = None

if load_clicked and event_name:
    try:
        with st.spinner("Retrieving session data from FastF1. The first load can take a few minutes..."):
            st.session_state.laps = load_session(year, event_name, session_name)
            st.session_state.session_label = f"{year} {event_name} — {session_name}"
    except Exception as exc:
        st.error("The session could not be loaded. It may not have taken place yet, or timing data may be unavailable.")
        st.exception(exc)

laps = st.session_state.laps
if laps is None or laps.empty:
    st.info("Choose a season, Grand Prix and session in the sidebar, then select **Load session data**.")
    st.subheader("What this project investigates")
    c1,c2,c3 = st.columns(3)
    c1.metric("Analysis area", "Race pace")
    c2.metric("Analysis area", "Tire strategy")
    c3.metric("Analysis area", "Pit stops")
    st.markdown("""
    **Analytical questions**
    - Which drivers showed the strongest clean-lap pace?
    - How did lap times evolve across tire stints?
    - How many pit stops did drivers make, and when?
    - Where are the largest differences between competitors?

    *No race data is fabricated in this dashboard. Charts populate after a real session is successfully loaded.*
    """)
    st.stop()

st.success(f"Loaded: {st.session_state.session_label} · {len(laps):,} lap records")

# Normalize useful columns
for col in ["LapTime", "PitInTime", "PitOutTime", "Sector1Time", "Sector2Time", "Sector3Time"]:
    if col in laps:
        laps[col + "_s"] = laps[col].dt.total_seconds()

valid = laps.dropna(subset=["LapTime_s"]).copy()
if "IsAccurate" in valid:
    valid = valid[valid["IsAccurate"] == True]
if "PitInTime" in valid:
    valid = valid[valid["PitInTime"].isna()]
if "PitOutTime" in valid:
    valid = valid[valid["PitOutTime"].isna()]

drivers = sorted(laps["Driver"].dropna().unique().tolist())
driver_colors = {r["Abbreviation"]: r.get("TeamColor", "E10600") for _, r in laps[["Driver","Team"]].drop_duplicates().iterrows()} if "Team" in laps else {}

best = valid["LapTime_s"].min() if not valid.empty else float("nan")
median = valid["LapTime_s"].median() if not valid.empty else float("nan")
stops = laps.groupby("Driver")["PitInTime"].count().sum() if "PitInTime" in laps else 0
a,b,c,d = st.columns(4)
a.metric("Drivers", f"{len(drivers)}")
b.metric("Valid laps", f"{len(valid):,}")
c.metric("Fastest lap", fmt_time(best))
d.metric("Recorded pit entries", f"{int(stops)}")

tab1, tab2, tab3, tab4 = st.tabs(["Race overview", "Driver pace", "Tire strategy", "Pit-stop analysis"])

with tab1:
    st.subheader("Session classification")
    if not valid.empty:
        summary = valid.groupby(["Driver","Team"], as_index=False).agg(
            Laps=("LapNumber","count"), BestLap=("LapTime_s","min"), MedianLap=("LapTime_s","median")
        ).sort_values("BestLap")
        summary["Best lap"] = summary["BestLap"].map(fmt_time)
        summary["Median lap"] = summary["MedianLap"].map(fmt_time)
        st.dataframe(summary[["Driver","Team","Laps","Best lap","Median lap"]], use_container_width=True, hide_index=True)
        fig = px.bar(summary.sort_values("MedianLap"), x="MedianLap", y="Driver", color="Team",
                     orientation="h", title="Median valid lap time by driver (lower is faster)",
                     labels={"MedianLap":"Median lap time (seconds)"})
        fig.update_layout(template="plotly_dark", height=500, legend_title="Team")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning("No valid lap times were available for this session.")

with tab2:
    st.subheader("Compare driver lap-time traces")
    selected = st.multiselect("Select drivers", drivers, default=drivers[:min(4,len(drivers))])
    pace = valid[valid["Driver"].isin(selected)]
    if not pace.empty:
        fig = px.line(pace, x="LapNumber", y="LapTime_s", color="Driver", markers=False,
                      hover_data=["Compound","TyreLife"] if "Compound" in pace else ["Driver"],
                      labels={"LapNumber":"Lap number","LapTime_s":"Lap time (seconds)"},
                      title="Lap-by-lap pace comparison")
        fig.update_layout(template="plotly_dark", height=520)
        st.plotly_chart(fig, use_container_width=True)
        st.caption("Interpretation: lower points indicate faster laps. Traffic, pit in/out laps, safety cars and changing conditions can affect comparisons.")
    else:
        st.info("Select at least one driver with valid lap data.")

with tab3:
    st.subheader("Tire stint and degradation view")
    tire_driver = st.selectbox("Driver", drivers, key="tire_driver")
    tire = laps[laps["Driver"] == tire_driver].copy()
    if "Stint" in tire and "Compound" in tire:
        tire["LapTimeSeconds"] = tire["LapTime_s"]
        tire = tire.dropna(subset=["LapTimeSeconds"])
        fig = px.scatter(tire, x="TyreLife", y="LapTimeSeconds", color="Compound",
                         symbol="Stint", hover_data=["LapNumber","Stint"],
                         title=f"{tire_driver}: lap time by tire age",
                         labels={"TyreLife":"Tire age (laps)","LapTimeSeconds":"Lap time (seconds)"})
        fig.update_layout(template="plotly_dark", height=500)
        st.plotly_chart(fig, use_container_width=True)
        stint_summary = tire.groupby(["Stint","Compound"], as_index=False).agg(
            Laps=("LapNumber","count"), Start_tire_age=("TyreLife","min"), End_tire_age=("TyreLife","max"),
            Median_lap=("LapTimeSeconds","median")
        )
        st.dataframe(stint_summary, use_container_width=True, hide_index=True)
    else:
        st.info("Tire compound or stint data is not available in this session.")

with tab4:
    st.subheader("Pit-stop patterns")
    if "PitInTime" in laps:
        pit = laps.dropna(subset=["PitInTime"]).copy()
        if not pit.empty:
            pit_summary = pit.groupby("Driver", as_index=False).agg(PitStops=("PitInTime","count"))
            fig = px.bar(pit_summary.sort_values("PitStops", ascending=False), x="Driver", y="PitStops",
                         color="PitStops", title="Recorded pit entries by driver")
            fig.update_layout(template="plotly_dark", height=420, coloraxis_showscale=False)
            st.plotly_chart(fig, use_container_width=True)
            st.dataframe(pit[["Driver","LapNumber","PitInTime","PitOutTime"]].sort_values(["Driver","LapNumber"]),
                         use_container_width=True, hide_index=True)
            st.caption("Pit entries are identified from timing records. This is not a direct measurement of stationary pit-lane service duration.")
        else:
            st.info("No pit entry records were found in the selected session.")
    else:
        st.info("Pit timing fields are not available.")

st.divider()
st.markdown("**Project note:** This is an independent portfolio analysis using publicly accessible timing data. It is not affiliated with Formula 1, the FIA, or any racing team.")
