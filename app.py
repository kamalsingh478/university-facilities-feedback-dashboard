import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="University Facilities Feedback & Satisfaction", page_icon="🏫", layout="wide")

DATA_FILE = "cleaned_feedback.csv"
DEMO_DATA = True  # set to False once real survey responses are loaded
DEMO_NOTE = ("Demonstration data: semester, study year and university values are synthetic and the ratings come from a "
             "different survey. These are NOT actual Bahria University survey responses.")
META_COLS = ["Response ID", "Gender", "Age Group", "Religion", "Study Level",
             "Study Year", "Semester", "University"]
FILTER_COLS = ["Gender", "Age Group", "Study Year", "Semester"]
UNIDENTIFIED = "Unidentified Facility"
MIN_GROUP = 30  # minimum responses before a group comparison is shown


@st.cache_data
def load_data(path):
    return pd.read_csv(path)


def facility_summary(frame, facilities):
    rows = []
    for f in facilities:
        s = frame[f].dropna()
        rows.append({"Facility": f, "Responses": len(s),
                     "Average Rating": round(s.mean(), 2) if len(s) else None,
                     "Satisfied %": round((s >= 4).mean() * 100, 1) if len(s) else None})
    return pd.DataFrame(rows).sort_values("Average Rating", ascending=False).reset_index(drop=True)


def observations(summary):
    s = summary.dropna(subset=["Average Rating"])
    if s.empty:
        return ["Not enough data for observations."]
    top, low = s.iloc[0], s.iloc[-1]
    out = [f"Highest rated: **{top['Facility']}** (average {top['Average Rating']:.2f}/5, {top['Satisfied %']:.1f}% satisfied).",
           f"Lowest rated: **{low['Facility']}** (average {low['Average Rating']:.2f}/5, {low['Satisfied %']:.1f}% satisfied)."]
    below = s[s["Satisfied %"] < 50]["Facility"].tolist()
    if below:
        out.append("Facilities with fewer than 50% satisfied ratings: " + ", ".join(f"**{b}**" for b in below) + ".")
    out.append("These are descriptive observations from the filtered responses, not proof of cause and effect.")
    return out


df = load_data(DATA_FILE)
facilities_all = [c for c in df.columns if c not in META_COLS]

st.title("🏫 University Facilities Feedback & Satisfaction Analysis")
if DEMO_DATA:
    st.warning(DEMO_NOTE)

# ---------- Sidebar filters ----------
st.sidebar.header("Filters")
filtered = df.copy()
for col in FILTER_COLS:
    if col in df.columns:
        options = sorted(df[col].dropna().unique().tolist())
        chosen = st.sidebar.multiselect(col, options, default=options)
        filtered = filtered[filtered[col].isin(chosen)]
include_unid = st.sidebar.checkbox(f"Include '{UNIDENTIFIED}' (meaning unconfirmed)", value=False)
facilities = [f for f in facilities_all if include_unid or f != UNIDENTIFIED]
picked = st.sidebar.multiselect("Facilities to show", facilities, default=facilities)

if filtered.empty:
    st.error("No responses match the selected filters. Please widen your selection.")
    st.stop()
if not picked:
    st.error("Please select at least one facility.")
    st.stop()

summary = facility_summary(filtered, picked)
all_ratings = filtered[picked].stack()

# ---------- KPIs ----------
c1, c2, c3, c4 = st.columns(4)
c1.metric("Responses", f"{len(filtered)}")
c2.metric("Overall average rating", f"{all_ratings.mean():.2f} / 5")
c3.metric("Overall satisfaction", f"{(all_ratings >= 4).mean() * 100:.1f}%")
c4.metric("Lowest-rated facility", summary.iloc[-1]["Facility"])
st.caption("Satisfaction % = share of valid ratings of 4 (Satisfied) or 5 (Very Satisfied). Scale: 1 = Very Dissatisfied, 5 = Very Satisfied.")
if len(filtered) < MIN_GROUP:
    st.info(f"Only {len(filtered)} responses match these filters; treat the results with caution.")

tab1, tab2, tab3, tab4 = st.tabs(["Facility comparison", "Rating distribution", "Student groups", "Key observations"])

with tab1:
    a, b = st.columns(2)
    fig = px.bar(summary.sort_values("Average Rating"), x="Average Rating", y="Facility", orientation="h",
                 text="Average Rating", range_x=[1, 5], title="Average rating by facility")
    a.plotly_chart(fig, width="stretch")
    fig = px.bar(summary.sort_values("Satisfied %"), x="Satisfied %", y="Facility", orientation="h",
                 text="Satisfied %", range_x=[0, 100], title="Satisfaction % by facility")
    b.plotly_chart(fig, width="stretch")
    st.dataframe(summary, width="stretch", hide_index=True)
    st.download_button("Download summary (CSV)", summary.to_csv(index=False).encode("utf-8"),
                       "facility_summary.csv", "text/csv")

with tab2:
    dist = (filtered[picked].melt(var_name="Facility", value_name="Rating").dropna()
            .groupby(["Facility", "Rating"]).size().reset_index(name="Count"))
    dist["Share %"] = dist["Count"] / dist.groupby("Facility")["Count"].transform("sum") * 100
    dist["Rating"] = dist["Rating"].astype(int).astype(str)
    fig = px.bar(dist, x="Share %", y="Facility", color="Rating", orientation="h",
                 category_orders={"Rating": ["1", "2", "3", "4", "5"]},
                 title="Share of each rating by facility (100% stacked)")
    st.plotly_chart(fig, width="stretch")

with tab3:
    group_col = st.selectbox("Compare facilities across", [c for c in FILTER_COLS if c in df.columns])
    counts = filtered[group_col].value_counts()
    keep = counts[counts >= MIN_GROUP].index
    if len(keep) < 2:
        st.info(f"Fewer than two groups have at least {MIN_GROUP} responses, so no comparison is shown.")
    else:
        g = filtered[filtered[group_col].isin(keep)]
        heat = g.groupby(group_col)[picked].mean().round(2)
        fig = px.imshow(heat.T, text_auto=True, aspect="auto", color_continuous_scale="RdYlGn",
                        zmin=1, zmax=5, title=f"Average rating by {group_col}")
        st.plotly_chart(fig, width="stretch")
        st.caption(f"Groups with fewer than {MIN_GROUP} responses are hidden. Group sizes: "
                   + ", ".join(f"{k}: {v}" for k, v in counts[keep].items()))

with tab4:
    for line in observations(summary):
        st.markdown("- " + line)
