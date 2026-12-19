import html
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Campus Facilities Satisfaction", page_icon="🏛️", layout="wide")

# ------------------------------------------------------------------ settings
DATA_FILE = "cleaned_feedback.csv"
DEMO_DATA = True  # set to False once real survey responses are loaded
DEMO_NOTE = ("Demonstration data. Semester, study year and university are synthetic and the ratings come from a "
             "different survey. These are not actual Bahria University survey responses.")
META_COLS = ["Response ID", "Gender", "Age Group", "Religion", "Study Level",
             "Study Year", "Semester", "University"]
FILTER_COLS = ["Gender", "Age Group", "Study Year", "Semester"]
UNIDENTIFIED = "Unidentified Facility"
MIN_GROUP = 30

INK, MUTED, NAVY = "#1B2536", "#5B6678", "#10264A"
TEAL, AMBER, CORAL = "#1F9E89", "#E9A23B", "#E2574C"
RATING_COLORS = {"1": "#C8453B", "2": "#EE8F6E", "3": "#D9DEE7", "4": "#6CC3B1", "5": "#1F9E89"}
FONT = "DM Sans, Segoe UI, sans-serif"

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;700&family=DM+Serif+Display&display=swap');
html, body, [class*="css"], .stMarkdown, button, input {{ font-family: {FONT}; }}
header[data-testid="stHeader"] {{ background: transparent; }}
#MainMenu, footer {{ visibility: hidden; }}
.block-container {{ padding-top: 1.4rem; max-width: 1300px; }}
[data-testid="stSidebar"] {{ background: #FFFFFF; border-right: 1px solid #DDE3EC; }}
.hero {{ background: {NAVY}; border-radius: 14px; padding: 30px 34px; margin-bottom: 18px; color: #fff; }}
.hero h1 {{ font-family: 'DM Serif Display', Georgia, serif; font-weight: 400; font-size: 2.3rem;
           margin: 0 0 6px 0; color: #fff; line-height: 1.15; }}
.hero p {{ margin: 0; color: #B9C6DB; font-size: 1.02rem; max-width: 62ch; }}
.demo {{ background: #FFF4DE; border-left: 5px solid {AMBER}; border-radius: 6px; padding: 10px 14px;
        color: #6B4A0E; font-size: .92rem; margin-bottom: 16px; }}
.kpi {{ background: #fff; border: 1px solid #DDE3EC; border-radius: 10px; padding: 16px 18px; height: 100%;
       border-top: 4px solid var(--c); }}
.kpi .l {{ color: {MUTED}; font-size: .88rem; margin-bottom: 4px; }}
.kpi .v {{ font-size: 1.9rem; font-weight: 700; color: {INK}; line-height: 1.15; }}
.kpi .s {{ color: {MUTED}; font-size: .82rem; margin-top: 2px; }}
.panel {{ background: #fff; border: 1px solid #DDE3EC; border-radius: 10px; padding: 8px 18px 14px 18px; }}
.item {{ display: flex; justify-content: space-between; align-items: center; padding: 10px 0;
        border-bottom: 1px solid #EEF1F6; }}
.item:last-child {{ border-bottom: none; }}
.item b {{ color: {INK}; }}
.chip {{ font-size: .82rem; font-weight: 700; padding: 3px 10px; border-radius: 99px; color: #fff; }}
h3.sec {{ font-family: 'DM Serif Display', Georgia, serif; font-weight: 400; color: {NAVY}; margin: 6px 0 2px 0; }}
.stTabs [data-baseweb="tab-list"] {{ gap: 6px; }}
.stTabs [data-baseweb="tab"] {{ background: #E8EDF4; border-radius: 8px 8px 0 0; padding: 8px 18px; }}
.stTabs [aria-selected="true"] {{ background: #fff; color: {NAVY}; font-weight: 700; }}
</style>
""", unsafe_allow_html=True)


# ------------------------------------------------------------------ helpers
@st.cache_data
def load_data(path):
    return pd.read_csv(path)


def band(pct):
    if pct >= 60:
        return "Strong", TEAL
    if pct >= 45:
        return "Moderate", AMBER
    return "Needs attention", CORAL


def facility_summary(frame, facilities):
    rows = []
    for f in facilities:
        s = frame[f].dropna()
        rows.append({"Facility": f, "Responses": len(s),
                     "Average Rating": round(s.mean(), 2) if len(s) else None,
                     "Satisfied %": round((s >= 4).mean() * 100, 1) if len(s) else None})
    return (pd.DataFrame(rows).dropna(subset=["Satisfied %"])
            .sort_values("Satisfied %", ascending=False).reset_index(drop=True))


def style(fig, height=None, title=None):
    fig.update_layout(font_family=FONT, font_color=INK, paper_bgcolor="rgba(0,0,0,0)",
                      plot_bgcolor="rgba(0,0,0,0)", margin=dict(l=0, r=16, t=46 if title else 10, b=0),
                      title=dict(text=title, font=dict(size=17, family="DM Serif Display, Georgia, serif", color=NAVY)) if title else None,
                      height=height)
    return fig


def kpi(label, value, sub, color):
    return (f'<div class="kpi" style="--c:{color}"><div class="l">{html.escape(label)}</div>'
            f'<div class="v">{html.escape(str(value))}</div><div class="s">{html.escape(sub)}</div></div>')


def item_list(rows):
    out = '<div class="panel">'
    for _, r in rows.iterrows():
        name, color = band(r["Satisfied %"])
        out += (f'<div class="item"><span><b>{html.escape(r["Facility"])}</b><br>'
                f'<span style="color:{MUTED};font-size:.85rem">Average {r["Average Rating"]:.2f} of 5</span></span>'
                f'<span class="chip" style="background:{color}">{r["Satisfied %"]:.0f}% satisfied</span></div>')
    return out + "</div>"


# ------------------------------------------------------------------ data + filters
df = load_data(DATA_FILE)
facilities_all = [c for c in df.columns if c not in META_COLS]

st.sidebar.markdown("### Filter responses")
filtered = df.copy()
for col in FILTER_COLS:
    if col in df.columns:
        options = sorted(df[col].dropna().unique().tolist())
        chosen = st.sidebar.multiselect(col, options, default=options)
        filtered = filtered[filtered[col].isin(chosen)]
st.sidebar.markdown("### Facilities")
include_unid = st.sidebar.checkbox(f"Include {UNIDENTIFIED} (meaning unconfirmed)", value=False)
facilities = [f for f in facilities_all if include_unid or f != UNIDENTIFIED]
picked = st.sidebar.multiselect("Show facilities", facilities, default=facilities)

st.markdown("""<div class="hero"><h1>Campus Facilities Satisfaction</h1>
<p>How students rate university facilities, which ones they are happiest with, and where ratings fall short.</p></div>""",
            unsafe_allow_html=True)
if DEMO_DATA:
    st.markdown(f'<div class="demo"><b>Demonstration data.</b> {html.escape(DEMO_NOTE.split(". ", 1)[1])}</div>',
                unsafe_allow_html=True)

if filtered.empty:
    st.error("No responses match these filters. Select more options in the sidebar to see results.")
    st.stop()
if not picked:
    st.error("No facilities selected. Choose at least one facility in the sidebar.")
    st.stop()

summary = facility_summary(filtered, picked)
ratings = filtered[picked].stack()
overall_sat = (ratings >= 4).mean() * 100
b_name, b_color = band(overall_sat)

# ------------------------------------------------------------------ KPI strip
k = st.columns(4)
k[0].markdown(kpi("Responses", f"{len(filtered)}", f"of {len(df)} in the dataset", NAVY), unsafe_allow_html=True)
k[1].markdown(kpi("Average rating", f"{ratings.mean():.2f} / 5", "across selected facilities", "#4C6FA5"), unsafe_allow_html=True)
k[2].markdown(kpi("Overall satisfaction", f"{overall_sat:.1f}%", f"{b_name}: ratings of 4 or 5", b_color), unsafe_allow_html=True)
low = summary.iloc[-1]
k[3].markdown(kpi("Lowest satisfaction", low["Facility"], f"{low['Satisfied %']:.1f}% satisfied", CORAL), unsafe_allow_html=True)
if len(filtered) < MIN_GROUP:
    st.info(f"Only {len(filtered)} responses match these filters, so treat the results with caution.")
st.write("")

tab1, tab2, tab3, tab4 = st.tabs(["Facility ranking", "Rating mix", "Student groups", "Insights"])

# ------------------------------------------------------------------ tab 1
with tab1:
    st.markdown('<h3 class="sec">Satisfaction by facility</h3>', unsafe_allow_html=True)
    st.caption("Share of ratings that are 4 (Satisfied) or 5 (Very Satisfied). Colors: 60% and above strong, 45 to 59% moderate, below 45% needs attention.")
    s = summary.sort_values("Satisfied %")
    fig = go.Figure(go.Bar(x=s["Satisfied %"], y=s["Facility"], orientation="h",
                           marker_color=[band(v)[1] for v in s["Satisfied %"]],
                           text=[f"{v:.0f}%" for v in s["Satisfied %"]], textposition="outside",
                           customdata=s[["Average Rating", "Responses"]],
                           hovertemplate="<b>%{y}</b><br>Satisfied: %{x:.1f}%<br>Average: %{customdata[0]}<br>Responses: %{customdata[1]}<extra></extra>"))
    fig.add_vline(x=50, line_dash="dot", line_color=MUTED, annotation_text="50%", annotation_position="top")
    fig.update_xaxes(range=[0, 105], showgrid=False, ticksuffix="%")
    fig.update_yaxes(showgrid=False)
    st.plotly_chart(style(fig, height=max(380, 34 * len(s))), width="stretch")
    st.markdown('<h3 class="sec">Ratings table</h3>', unsafe_allow_html=True)
    st.dataframe(summary, hide_index=True, width="stretch", column_config={
        "Average Rating": st.column_config.ProgressColumn("Average rating (1-5)", min_value=1, max_value=5, format="%.2f"),
        "Satisfied %": st.column_config.ProgressColumn("Satisfied %", min_value=0, max_value=100, format="%.1f%%")})
    st.download_button("Download summary (CSV)", summary.to_csv(index=False).encode("utf-8"),
                       "facility_summary.csv", "text/csv")

# ------------------------------------------------------------------ tab 2
with tab2:
    st.markdown('<h3 class="sec">How ratings are spread</h3>', unsafe_allow_html=True)
    st.caption("Each bar shows the share of students giving 1 to 5. Facilities are ordered by satisfaction.")
    dist = (filtered[picked].melt(var_name="Facility", value_name="Rating").dropna()
            .groupby(["Facility", "Rating"]).size().reset_index(name="Count"))
    dist["Share %"] = dist["Count"] / dist.groupby("Facility")["Count"].transform("sum") * 100
    dist["Rating"] = dist["Rating"].astype(int).astype(str)
    fig = px.bar(dist, x="Share %", y="Facility", color="Rating", orientation="h",
                 color_discrete_map=RATING_COLORS, category_orders={
                     "Rating": ["1", "2", "3", "4", "5"], "Facility": summary["Facility"].tolist()[::-1]})
    fig.update_traces(hovertemplate="<b>%{y}</b><br>Rating %{fullData.name}: %{x:.1f}%<extra></extra>")
    fig.update_xaxes(range=[0, 100], ticksuffix="%", showgrid=False)
    fig.update_yaxes(title=None)
    fig.update_layout(legend=dict(orientation="h", y=1.06, title="Rating (1 = Very Dissatisfied, 5 = Very Satisfied)"))
    st.plotly_chart(style(fig, height=max(420, 36 * len(summary))), width="stretch")

# ------------------------------------------------------------------ tab 3
with tab3:
    st.markdown('<h3 class="sec">Compare student groups</h3>', unsafe_allow_html=True)
    group_col = st.selectbox("Group students by", [c for c in FILTER_COLS if c in df.columns])
    counts = filtered[group_col].value_counts()
    keep = counts[counts >= MIN_GROUP].index
    if len(keep) < 2:
        st.info(f"Fewer than two groups have {MIN_GROUP} or more responses, so no comparison is shown. Widen the filters to include more students.")
    else:
        g = filtered[filtered[group_col].isin(keep)]
        heat = g.groupby(group_col)[summary["Facility"].tolist()].mean().round(2)
        fig = px.imshow(heat.T, text_auto=".2f", aspect="auto", zmin=1, zmax=5,
                        color_continuous_scale=[[0, CORAL], [0.5, "#F4F1E8"], [1, TEAL]])
        fig.update_xaxes(title=None, side="top")
        fig.update_yaxes(title=None)
        fig.update_layout(coloraxis_colorbar=dict(title="Avg rating"))
        st.plotly_chart(style(fig, height=max(420, 36 * len(heat.columns))), width="stretch")
        st.caption(f"Average rating (1 to 5) by {group_col}. Groups under {MIN_GROUP} responses are hidden. Group sizes: "
                   + ", ".join(f"{a}: {b}" for a, b in counts[keep].items()))

# ------------------------------------------------------------------ tab 4
with tab4:
    st.markdown('<h3 class="sec">What stands out</h3>', unsafe_allow_html=True)
    n = min(3, len(summary))
    a, b = st.columns(2)
    a.markdown("**Highest satisfaction**")
    a.markdown(item_list(summary.head(n)), unsafe_allow_html=True)
    b.markdown("**Lowest satisfaction**")
    b.markdown(item_list(summary.tail(n).iloc[::-1]), unsafe_allow_html=True)
    below = summary[summary["Satisfied %"] < 50]["Facility"].tolist()
    st.write("")
    if below:
        st.markdown("Facilities where fewer than half of the ratings are 4 or 5: "
                    + ", ".join(f"**{x}**" for x in below) + ".")
    else:
        st.markdown("Every selected facility has at least half of its ratings at 4 or 5.")
    st.caption("These are descriptive observations based on the filtered responses. They do not show cause and effect.")
