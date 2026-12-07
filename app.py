import streamlit as st
import geopandas as gpd
import pandas as pd
import plotly.express as px
from streamlit.components.v1 import html
from pathlib import Path

st.set_page_config(page_title="Boston Heat & Tree Canopy", page_icon="🌳", layout="wide", initial_sidebar_state="expanded")
BASE = Path(__file__).resolve().parent

st.markdown("""<style>
:root {--ink:#18243a;--muted:#64748b;--green:#20866b;--line:#e6ebf0}
.stApp, [data-testid="stAppViewContainer"] {background:#f5f7fa;color:#18243a}
[data-testid="stSidebar"] {background:#14243b}
[data-testid="stSidebar"] * {color:#e9f0f7 !important}
[data-testid="stSidebar"] [role="radiogroup"] label {padding:8px 10px;border-radius:8px}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {background:#253e5b}
.block-container {max-width:1450px;padding-top:1.8rem;padding-bottom:3rem}
h1,h2,h3 {color:#18243a !important;letter-spacing:-.025em}
[data-testid="stMetric"] {background:white;border:1px solid #e5eaf0;border-radius:13px;padding:18px 20px;box-shadow:0 3px 12px rgba(18,36,59,.04)}
[data-testid="stMetricLabel"] {color:#65758b}
[data-testid="stMetricValue"] {color:#17243a;font-weight:750}
[data-testid="stVerticalBlockBorderWrapper"]>div {border-color:#e6ebf0 !important}
[data-testid="stDataFrame"], [data-testid="stPlotlyChart"] {background:white;border-radius:12px}
.stButton>button {border-radius:9px}
.hero {background:linear-gradient(110deg,#14243b,#205b61);border-radius:16px;padding:27px 32px;color:#fff;margin-bottom:20px}
.hero .eyebrow {font-size:12px;letter-spacing:.16em;color:#b9e0d7;font-weight:700}
.hero h1 {color:white !important;margin:5px 0;font-size:32px}
.hero p {color:#e1ecef;margin:0}
.section-note {color:#617286;font-size:14px}
/* polish-global */
[data-testid="stTabs"] [data-baseweb="tab-list"] {gap:8px}
[data-testid="stTabs"] button[data-baseweb="tab"] {background:#ffffff;border:1px solid #d5dde6;border-radius:10px;padding:8px 20px;height:auto}
[data-testid="stTabs"] button[data-baseweb="tab"] p {color:#475569 !important;font-weight:600}
[data-testid="stTabs"] button[data-baseweb="tab"]:hover {border-color:#20866b;background:#f3f9f6}
[data-testid="stTabs"] button[data-baseweb="tab"][aria-selected="true"] {background:#e3f2ec;border-color:#20866b}
[data-testid="stTabs"] button[data-baseweb="tab"][aria-selected="true"] p {color:#14634f !important}
[data-testid="stTabs"] [data-baseweb="tab-highlight"] {background:#20866b !important;height:3px}
[data-testid="stTabs"] [data-baseweb="tab-border"] {background:#e3e9ef !important}
[data-testid="stAlert"] [data-baseweb="notification"], [data-testid="stAlertContainer"] {background:#eaf4f1 !important;border:1px solid #cfe5dd !important;border-left:4px solid #20866b !important;border-radius:12px !important}
[data-testid="stAlert"] [data-baseweb="notification"][kind="warning"], [data-testid="stAlertContainer"][kind="warning"] {background:#fff6ec !important;border:1px solid #f6dcc3 !important;border-left:4px solid #e47d45 !important}
[data-testid="stAlert"] *, [data-testid="stAlertContainer"] * {color:#18243a !important}
[data-testid="stSelectbox"] label p {color:#18243a !important;font-weight:600;font-size:14px}
[data-testid="stSelectbox"] div[data-baseweb="select"]>div {background:#ffffff !important;border:1px solid #d5dde6 !important;border-radius:10px !important;min-height:46px}
[data-testid="stSelectbox"] div[data-baseweb="select"] * {color:#18243a !important}
</style>""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    return gpd.read_file(BASE / 'data' / 'processed' / 'dashboard_master.geojson')

df = load_data()
df['hex_id'] = df['hex_id'].astype(str)
for c in ['Mean_p2_T_', 'canopy_pct_2019', 'canopy_pct_2024']:
    df[c] = pd.to_numeric(df[c], errors='coerce')
zero = df['heat_all_zero'].fillna(False).astype(bool)
df['heat_display'] = df['Mean_p2_T_'].where(~zero)
df['canopy_change_display'] = df['canopy_pct_2024'] - df['canopy_pct_2019']
valid_heat = df.dropna(subset=['heat_display']).copy()
valid_canopy = df.dropna(subset=['canopy_pct_2019', 'canopy_pct_2024']).copy()

st.sidebar.markdown('## 🌿 Boston Climate Lab')
st.sidebar.caption('Spatial Decision Support')
PAGES = ['Overview', 'Heat Exposure', 'Canopy Change', 'Area Comparison', 'Screening & Decision Support', 'Model Results']
page = st.sidebar.radio('Navigation', PAGES)
st.sidebar.divider()
st.sidebar.caption('Academic research prototype · Boston, MA')
st.sidebar.caption('2019 modeled heat · 2019–2024 canopy')

st.markdown('<div class="hero"><div class="eyebrow">URBAN ENVIRONMENT ANALYTICS</div><h1>Boston Urban Heat & Tree Canopy</h1><p>Interactive Spatial Decision Support Dashboard</p></div>', unsafe_allow_html=True)

def map_view(filename, height=610):
    p = BASE / filename
    if p.exists():
        html(p.read_text(encoding='utf-8'), height=height, scrolling=False)
    else:
        st.warning(f'Map unavailable: {filename}')


def chart_style(fig, height=350):

    fig.update_layout(
        template="plotly_white",
        height=height,
        autosize=True,

        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",

        font=dict(
            family="Arial, sans-serif",
            size=15,
            color="#18243A"
        ),

        margin=dict(
            l=65,
            r=30,
            t=45,
            b=65
        ),

        xaxis=dict(
            showticklabels=True,
            tickfont=dict(
                color="#18243A",
                size=14
            ),
            title_font=dict(
                color="#18243A",
                size=15
            ),
            showline=True,
            linecolor="#667085",
            ticks="outside",
            tickcolor="#667085",
            showgrid=False,
            zeroline=False
        ),

        yaxis=dict(
            showticklabels=True,
            tickfont=dict(
                color="#18243A",
                size=14
            ),
            title_font=dict(
                color="#18243A",
                size=15
            ),
            showgrid=True,
            gridcolor="#E5E7EB",
            zeroline=False
        ),

        legend=dict(
            font=dict(
                color="#18243A",
                size=13
            )
        ),

        legend_title_text=""
    )

    return fig

def section(title, caption=None):
    st.subheader(title)
    if caption:
        st.caption(caption)

def fmt(v, suffix='', digits=2):
    return 'N/A' if pd.isna(v) else f'{v:,.{digits}f}{suffix}'

if page == 'Overview':
    st.header('Project Overview')
    st.write('Explore modeled heat exposure, tree canopy coverage, and spatial variation across Boston hexagons.')
    a,b,c,d = st.columns(4)
    a.metric('Geographic Hexagons', f'{len(df):,}')
    b.metric('Team-Reported Sample', '617')
    c.metric('Team-Reported Net Canopy', '+151 acres')
    d.metric('All-Zero Heat Records', f'{int(zero.sum()):,}')
    st.caption('617 and +151 acres are team-reported, not independently recalculated here. The final 617 Hexagon IDs are pending.')
    left,right = st.columns([1.7,1], gap='large')
    with left:
        section('Geographic Coverage', 'Interactive hexagon map; click a hexagon to inspect attributes.')
        map_view('boston_hexagon_map.html', 560)
    with right:
        section('Research Snapshot')
        st.markdown('**Heat Exposure**  \n2019 modeled afternoon temperature across geographic hexagons.')
        st.markdown('**Tree Canopy**  \n2019 and 2024 coverage fields, currently used for exploratory comparisons.')
        st.markdown('**Decision Support**  \nFinal screening and model outputs will be integrated after team verification.')
        st.info('Modeled heat values are not direct thermometer readings. Changes in canopy alone do not establish causal cooling.')
    section('Explore the Analysis')
    x,y,z = st.columns(3)
    x.markdown('**🌡️ Heat Exposure**  \nMap, distribution, hottest hexagons, and search.')
    y.markdown('**🌳 Canopy Change**  \nCoverage comparison, distribution, and change ranking.')
    z.markdown('**⚖️ Area Comparison**  \nCompare two selected hexagons side by side.')

elif page == "Heat Exposure":

    import html as _h

    st.markdown("""<style>
    [data-testid="stSelectbox"] label p {color:#18243a !important;font-weight:600;font-size:14px}
    [data-testid="stSelectbox"] div[data-baseweb="select"]>div {background:#ffffff !important;border:1px solid #d5dde6 !important;border-radius:10px !important;min-height:46px;box-shadow:0 1px 3px rgba(18,36,59,.05)}
    [data-testid="stSelectbox"] div[data-baseweb="select"]>div:hover {border-color:#e47d45 !important}
    [data-testid="stSelectbox"] div[data-baseweb="select"]>div:focus-within {border-color:#e47d45 !important;box-shadow:0 0 0 3px rgba(228,125,69,.18) !important}
    [data-testid="stSelectbox"] div[data-baseweb="select"] * {color:#18243a !important}
    [data-testid="stSelectbox"] svg {fill:#64748b !important}
    div[data-baseweb="popover"] ul {background:#ffffff !important;border-radius:10px}
    div[data-baseweb="popover"] li {color:#18243a !important;background:#ffffff !important}
    div[data-baseweb="popover"] li:hover, div[data-baseweb="popover"] li[aria-selected="true"] {background:#fdf0e8 !important}
    .heat-card {background:#fff;border:1px solid #e3e9ef;border-radius:14px;padding:16px 18px;box-shadow:0 3px 14px rgba(18,36,59,.05)}
    .cmp-wrap {background:#fff;border:1px solid #e3e9ef;border-radius:14px;overflow:hidden;box-shadow:0 3px 14px rgba(18,36,59,.05);margin:6px 0 10px}
    table.cmp {width:100%;border-collapse:collapse;font-size:15px}
    table.cmp thead th {background:linear-gradient(110deg,#14243b,#205b61);color:#fff;text-align:left;padding:12px 18px;font-weight:650}
    table.cmp tbody td {padding:11px 18px;color:#18243a;border-top:1px solid #edf1f5;font-variant-numeric:tabular-nums}
    table.cmp tbody tr:nth-child(even) {background:#f8fafc}
    table.cmp tbody tr:hover {background:#fdf6f0}
    table.cmp td.rk {width:56px;color:#64748b;font-weight:700}
    table.cmp td.id {font-weight:600}
    table.cmp td.bar {width:48%}
    .bar-track {display:flex;align-items:center;gap:10px}
    .bar-fill {height:10px;border-radius:6px;background:linear-gradient(90deg,#f2b27f,#d9582b)}
    .bar-val {font-weight:700;min-width:70px;text-align:right;color:#18243a}
    </style>""", unsafe_allow_html=True)

    st.header("Heat Exposure")

    heat_vals = valid_heat["heat_display"]
    heat_mean = heat_vals.mean()

    a, b, c, d = st.columns(4)
    a.metric("Total Hexagons", f"{len(df):,}")
    b.metric("Nonzero Heat Records", f"{len(valid_heat):,}")
    c.metric("All-Zero Heat Records", f"{int(zero.sum()):,}")
    d.metric("Mean Modeled Heat", fmt(heat_mean, " °F"))

    left, right = st.columns([1.5, 1], gap="large")
    with left:
        section("Spatial Heat Map", "Click a hexagon to inspect its attributes.")
        map_view("heat_exposure_map.html", 540)
    with right:
        section("Temperature Distribution", "Dashed line marks the mean.")
        fig = px.histogram(
            valid_heat, x="heat_display", nbins=28,
            color_discrete_sequence=["#e47d45"],
            labels={"heat_display": "Modeled Temperature (°F)"}
        )
        fig.update_traces(marker_line_color="#ffffff", marker_line_width=1)
        fig.add_vline(
            x=heat_mean, line_dash="dash", line_color="#18243A", line_width=1.5,
            annotation_text=f"Mean {heat_mean:.1f}°F",
            annotation_position="top right",
            annotation_font=dict(color="#18243A", size=12)
        )
        fig.update_layout(yaxis_title="Hexagons", bargap=0.04)
        st.plotly_chart(chart_style(fig, 470), use_container_width=True)

    st.divider()

    section("Inspect a Hexagon", "Defaults to the hottest hexagon; pick any ID to compare it with the average.")
    ids = sorted(df["hex_id"].unique())
    hottest = valid_heat.loc[valid_heat["heat_display"].idxmax(), "hex_id"]
    selected = st.selectbox(
        "Hexagon ID", ids,
        index=ids.index(hottest) if hottest in ids else 0,
        key="heat_select"
    )
    r = df.loc[df["hex_id"].eq(selected)].iloc[0]

    if pd.isna(r["heat_display"]):
        st.warning("No valid heat value for this hexagon (all-zero record or missing field).")
    else:
        v = float(r["heat_display"])
        pct = (heat_vals < v).mean() * 100
        rank = int((heat_vals > v).sum()) + 1
        m1, m2, m3 = st.columns(3)
        m1.metric("Modeled Afternoon Temperature", fmt(v, " °F"))
        m2.metric("Difference from Mean", f"{v - heat_mean:+.2f} °F",
                  delta=f"{'above' if v >= heat_mean else 'below'} average",
                  delta_color="inverse")
        m3.metric("Heat Rank", f"#{rank} of {len(heat_vals):,}",
                  delta=f"hotter than {pct:.0f}% of hexagons", delta_color="off")

    section("Top 10 Modeled Temperatures", "Descriptive ranking only; not a screening priority list.")
    top = valid_heat.nlargest(10, "heat_display")[["hex_id", "heat_display"]].reset_index(drop=True)
    lo = float(valid_heat["heat_display"].min())
    hi = float(top["heat_display"].max())
    span = max(hi - lo, 1e-9)

    rows_html = ""
    for i, row in top.iterrows():
        t = float(row["heat_display"])
        width = 25 + 75 * (t - lo) / span
        rows_html += (
            f'<tr><td class="rk">{i + 1}</td>'
            f'<td class="id">{_h.escape(str(row["hex_id"]))}</td>'
            f'<td class="bar"><div class="bar-track">'
            f'<div class="bar-fill" style="width:{width:.1f}%"></div>'
            f'<span class="bar-val">{t:.2f}°F</span></div></td></tr>'
        )

    st.markdown(
        '<div class="cmp-wrap"><table class="cmp"><thead><tr>'
        '<th>#</th><th>Hexagon ID</th><th>Modeled Temperature</th>'
        f'</tr></thead><tbody>{rows_html}</tbody></table></div>',
        unsafe_allow_html=True
    )
    st.caption(
        "The team-reported 617-hexagon analysis sample has not yet been linked to specific IDs; "
        "do not treat these descriptive counts as final model sample counts."
    )

elif page == "Canopy Change":

    import html as _h

    st.markdown("""<style>
    [data-testid="stSelectbox"] label p {color:#18243a !important;font-weight:600;font-size:14px}
    [data-testid="stSelectbox"] div[data-baseweb="select"]>div {background:#ffffff !important;border:1px solid #d5dde6 !important;border-radius:10px !important;min-height:46px;box-shadow:0 1px 3px rgba(18,36,59,.05)}
    [data-testid="stSelectbox"] div[data-baseweb="select"]>div:hover {border-color:#20866b !important}
    [data-testid="stSelectbox"] div[data-baseweb="select"]>div:focus-within {border-color:#20866b !important;box-shadow:0 0 0 3px rgba(32,134,107,.15) !important}
    [data-testid="stSelectbox"] div[data-baseweb="select"] * {color:#18243a !important}
    [data-testid="stSelectbox"] svg {fill:#64748b !important}
    div[data-baseweb="popover"] ul {background:#ffffff !important;border-radius:10px}
    div[data-baseweb="popover"] li {color:#18243a !important;background:#ffffff !important}
    div[data-baseweb="popover"] li:hover, div[data-baseweb="popover"] li[aria-selected="true"] {background:#e8f3ef !important}
    [data-testid="stTabs"] button p {color:#18243a;font-weight:600}
    .cmp-wrap {background:#fff;border:1px solid #e3e9ef;border-radius:14px;overflow:hidden;box-shadow:0 3px 14px rgba(18,36,59,.05);margin:6px 0 10px}
    table.cmp {width:100%;border-collapse:collapse;font-size:15px}
    table.cmp thead th {background:linear-gradient(110deg,#14243b,#205b61);color:#fff;text-align:left;padding:12px 18px;font-weight:650}
    table.cmp thead th.r {text-align:right}
    table.cmp tbody td {padding:11px 18px;color:#18243a;border-top:1px solid #edf1f5;font-variant-numeric:tabular-nums}
    table.cmp tbody tr:nth-child(even) {background:#f8fafc}
    table.cmp tbody tr:hover {background:#eef6f3}
    table.cmp td.rk {width:50px;color:#64748b;font-weight:700}
    table.cmp td.id {font-weight:600}
    table.cmp td.num {text-align:right;color:#475569}
    table.cmp td.bar {width:34%}
    .bar-track {display:flex;align-items:center;gap:10px}
    .bar-fill {height:10px;border-radius:6px}
    .bar-up {background:linear-gradient(90deg,#9fd3bd,#1f8a6b)}
    .bar-down {background:linear-gradient(90deg,#f2b27f,#d9582b)}
    .bar-val {font-weight:700;min-width:78px;text-align:right;color:#18243a}
    </style>""", unsafe_allow_html=True)

    st.header("Tree Canopy Change · 2019–2024")
    st.caption("Exploratory percentage-point comparison; final verification of the 2019/2024 field definitions is pending.")

    chg = valid_canopy["canopy_change_display"]
    chg_mean = chg.mean()

    a, b, c, d = st.columns(4)
    a.metric("Hexagons with Both Years", f"{len(valid_canopy):,}")
    b.metric("Mean 2019 Coverage", fmt(valid_canopy["canopy_pct_2019"].mean(), "%"))
    c.metric("Mean 2024 Coverage", fmt(valid_canopy["canopy_pct_2024"].mean(), "%"))
    d.metric("Mean Change", fmt(chg_mean, " pp"))
    st.caption("These are unweighted hexagon averages, not Boston-wide area-weighted canopy coverage.")

    left, right = st.columns([1.5, 1], gap="large")
    with left:
        section("Canopy Change Map", "Click a hexagon to inspect its attributes.")
        map_view("canopy_change_map.html", 540)
    with right:
        section("Change Distribution", "Solid line = no change; dashed line = mean.")
        fig = px.histogram(
            valid_canopy, x="canopy_change_display", nbins=30,
            color_discrete_sequence=["#24866a"],
            labels={"canopy_change_display": "Canopy Change (pp)"}
        )
        fig.update_traces(marker_line_color="#ffffff", marker_line_width=1)
        fig.add_vline(x=0, line_color="#94a3b8", line_width=1.5)
        fig.add_vline(
            x=chg_mean, line_dash="dash", line_color="#18243A", line_width=1.5,
            annotation_text=f"Mean {chg_mean:+.2f} pp",
            annotation_position="top right",
            annotation_font=dict(color="#18243A", size=12)
        )
        fig.update_layout(yaxis_title="Hexagons", bargap=0.04)
        st.plotly_chart(chart_style(fig, 470), use_container_width=True)

    st.divider()

    section("Inspect a Hexagon", "Defaults to the hexagon with the largest canopy gain.")
    ids = sorted(df["hex_id"].unique())
    best = valid_canopy.loc[valid_canopy["canopy_change_display"].idxmax(), "hex_id"]
    selected = st.selectbox(
        "Hexagon ID", ids,
        index=ids.index(best) if best in ids else 0,
        key="canopy_select"
    )
    r = df.loc[df["hex_id"].eq(selected)].iloc[0]

    if pd.isna(r["canopy_pct_2019"]) or pd.isna(r["canopy_pct_2024"]):
        st.warning("Canopy values are missing for this hexagon.")
    else:
        v = float(r["canopy_change_display"])
        rank = int((chg > v).sum()) + 1
        pct = (chg < v).mean() * 100
        m1, m2, m3 = st.columns(3)
        m1.metric("Canopy 2019", fmt(r["canopy_pct_2019"], "%"))
        m2.metric("Canopy 2024", fmt(r["canopy_pct_2024"], "%"), delta=f"{v:+.2f} pp")
        m3.metric("Change Rank", f"#{rank} of {len(chg):,}",
                  delta=f"greater gain than {pct:.0f}% of hexagons", delta_color="off")

    def canopy_table(rows, kind):
        if rows.empty:
            st.info("No hexagons in this category.")
            return
        peak = max(float(rows["canopy_change_display"].abs().max()), 1e-9)
        body = ""
        for i, (_, row) in enumerate(rows.iterrows(), start=1):
            val = float(row["canopy_change_display"])
            width = 20 + 80 * abs(val) / peak
            body += (
                f'<tr><td class="rk">{i}</td>'
                f'<td class="id">{_h.escape(str(row["hex_id"]))}</td>'
                f'<td class="num">{row["canopy_pct_2019"]:.2f}%</td>'
                f'<td class="num">{row["canopy_pct_2024"]:.2f}%</td>'
                f'<td class="bar"><div class="bar-track">'
                f'<div class="bar-fill bar-{kind}" style="width:{width:.1f}%"></div>'
                f'<span class="bar-val">{val:+.2f} pp</span></div></td></tr>'
            )
        st.markdown(
            '<div class="cmp-wrap"><table class="cmp"><thead><tr>'
            '<th>#</th><th>Hexagon ID</th><th class="r">2019</th><th class="r">2024</th>'
            '<th>Change</th></tr></thead>'
            f'<tbody>{body}</tbody></table></div>',
            unsafe_allow_html=True
        )

    section("Top 10 Canopy Changes", "Descriptive ranking only; not a screening priority list.")
    tab1, tab2 = st.tabs(["Largest Increases", "Largest Decreases"])
    with tab1:
        inc = valid_canopy[valid_canopy["canopy_change_display"] > 0].nlargest(10, "canopy_change_display")
        canopy_table(inc, "up")
    with tab2:
        dec = valid_canopy[valid_canopy["canopy_change_display"] < 0].nsmallest(10, "canopy_change_display")
        canopy_table(dec, "down")

    st.caption("The team-reported +151 acres is not calculated from these percentage-point values.")

elif page == "Area Comparison":

    import html as _h
    import plotly.graph_objects as go

    # ---- Styling for this page (selectbox + comparison table) ----
    st.markdown("""<style>
    [data-testid="stSelectbox"] label p {color:#18243a !important;font-weight:600;font-size:14px}
    [data-testid="stSelectbox"] div[data-baseweb="select"]>div {background:#ffffff !important;border:1px solid #d5dde6 !important;border-radius:10px !important;min-height:46px;box-shadow:0 1px 3px rgba(18,36,59,.05);transition:all .15s ease}
    [data-testid="stSelectbox"] div[data-baseweb="select"]>div:hover {border-color:#20866b !important}
    [data-testid="stSelectbox"] div[data-baseweb="select"]>div:focus-within {border-color:#20866b !important;box-shadow:0 0 0 3px rgba(32,134,107,.15) !important}
    [data-testid="stSelectbox"] div[data-baseweb="select"] * {color:#18243a !important}
    [data-testid="stSelectbox"] svg {fill:#64748b !important}
    div[data-baseweb="popover"] ul {background:#ffffff !important;border-radius:10px}
    div[data-baseweb="popover"] li {color:#18243a !important;background:#ffffff !important}
    div[data-baseweb="popover"] li:hover, div[data-baseweb="popover"] li[aria-selected="true"] {background:#e8f3ef !important}

    .cmp-wrap {background:#fff;border:1px solid #e3e9ef;border-radius:14px;overflow:hidden;box-shadow:0 3px 14px rgba(18,36,59,.05);margin:6px 0 10px}
    table.cmp {width:100%;border-collapse:collapse;font-size:15px}
    table.cmp thead th {background:linear-gradient(110deg,#14243b,#205b61);color:#fff;text-align:left;padding:13px 18px;font-weight:650;letter-spacing:.02em}
    table.cmp thead th:not(:first-child) {text-align:right}
    table.cmp tbody td {padding:13px 18px;color:#18243a;border-top:1px solid #edf1f5}
    table.cmp tbody td:first-child {color:#475569;font-weight:600}
    table.cmp tbody td:not(:first-child) {text-align:right;font-variant-numeric:tabular-nums;font-weight:600}
    table.cmp tbody tr:nth-child(even) {background:#f8fafc}
    table.cmp tbody tr:hover {background:#eef6f3}
    table.cmp .na {color:#94a3b8;font-weight:500}
    table.cmp .pos {color:#1b7a5f}
    table.cmp .neg {color:#c2410c}
    </style>""", unsafe_allow_html=True)

    st.header("Area Comparison")

    ids = sorted(df["hex_id"].dropna().astype(str).unique())

    if len(ids) < 2:
        st.warning("At least two hexagons are required.")
    else:
        col_a, col_b = st.columns(2)

        hex_a = col_a.selectbox(
            "Hexagon A", ids, index=0, key="compact_hex_a"
        )
        hex_b = col_b.selectbox(
            "Hexagon B", ids, index=1, key="compact_hex_b"
        )

        if hex_a == hex_b:
            st.warning("Select two different hexagons.")
        else:
            ra = df.loc[df["hex_id"].eq(hex_a)].iloc[0]
            rb = df.loc[df["hex_id"].eq(hex_b)].iloc[0]

            def fmt(value, suffix="", signed=False):
                v = pd.to_numeric(value, errors="coerce")
                if pd.isna(v):
                    return "N/A"
                return (
                    f"{v:+.2f}{suffix}"
                    if signed else f"{v:.2f}{suffix}"
                )

            # Compact metrics: all information in one table
            metrics = pd.DataFrame({
                "Metric": [
                    "Modeled Afternoon Heat",
                    "Canopy 2019",
                    "Canopy 2024",
                    "Canopy Change"
                ],
                hex_a: [
                    fmt(ra["heat_display"], "°F"),
                    fmt(ra["canopy_pct_2019"], "%"),
                    fmt(ra["canopy_pct_2024"], "%"),
                    fmt(ra["canopy_change_display"], " pp", True)
                ],
                hex_b: [
                    fmt(rb["heat_display"], "°F"),
                    fmt(rb["canopy_pct_2019"], "%"),
                    fmt(rb["canopy_pct_2024"], "%"),
                    fmt(rb["canopy_change_display"], " pp", True)
                ]
            })

            def cell(v):
                v = str(v)
                if v == "N/A":
                    return '<span class="na">N/A</span>'
                cls = ""
                if v.endswith("pp"):
                    cls = "pos" if v.startswith("+") else ("neg" if v.startswith("-") else "")
                return f'<span class="{cls}">{_h.escape(v)}</span>'

            head = "".join(f"<th>{_h.escape(str(c))}</th>" for c in metrics.columns)
            body = "".join(
                "<tr>" + f"<td>{_h.escape(str(r.iloc[0]))}</td>"
                + "".join(f"<td>{cell(x)}</td>" for x in r.iloc[1:]) + "</tr>"
                for _, r in metrics.iterrows()
            )
            st.markdown(
                f'<div class="cmp-wrap"><table class="cmp"><thead><tr>{head}</tr></thead>'
                f'<tbody>{body}</tbody></table></div>',
                unsafe_allow_html=True
            )

            # Small grouped bar chart
            st.markdown("#### Canopy Coverage Comparison")

            fig = go.Figure()

            for year, field, color in [
                ("2019", "canopy_pct_2019", "#A6CEBC"),
                ("2024", "canopy_pct_2024", "#278267")
            ]:
                vals = [
                    pd.to_numeric(ra[field], errors="coerce"),
                    pd.to_numeric(rb[field], errors="coerce")
                ]

                fig.add_bar(
                    name=year,
                    x=[hex_a, hex_b],
                    y=vals,
                    marker_color=color,
                    text=[
                        f"{v:.2f}%" if pd.notna(v) else "N/A"
                        for v in vals
                    ],
                    textposition="outside"
                )

            values = [
                pd.to_numeric(row[field], errors="coerce")
                for row in [ra, rb]
                for field in [
                    "canopy_pct_2019",
                    "canopy_pct_2024"
                ]
            ]
            valid = [float(v) for v in values if pd.notna(v)]
            ymax = max(valid, default=0)

            fig.update_layout(
                template="plotly_white",
                barmode="group",
                height=230,
                margin=dict(l=40, r=15, t=35, b=25),
                paper_bgcolor="#FFFFFF",
                plot_bgcolor="#FFFFFF",
                font=dict(color="#18243A", size=12),
                legend=dict(
                    orientation="h",
                    x=1,
                    y=1.2,
                    xanchor="right",
                    title=None,
                    font=dict(color="#18243A", size=13)
                ),
                xaxis=dict(
                    title=None,
                    tickfont=dict(color="#18243A")
                ),
                yaxis=dict(
                    title=dict(text="Coverage (%)", font=dict(color="#18243A", size=13)),
                    tickfont=dict(color="#18243A"),
                    range=[0, max(ymax * 1.3, 0.1)],
                    gridcolor="#E8EDF2"
                )
            )

            fig.update_traces(
                marker_line_width=0,
                textfont=dict(color="#18243A", size=12),
                cliponaxis=False
            )

            st.plotly_chart(
                fig,
                use_container_width=True,
                config={"displayModeBar": False}
            )

            st.caption(
                "Exploratory comparison. Canopy definitions "
                "require final verification."
            )
elif page == 'Screening & Decision Support':
    st.header('Screening & Decision Support')
    st.info('Awaiting team-provided per-hexagon screening categories, scores, and sensitivity results.')
    a,b,c = st.columns(3)
    a.metric('Consistently Flagged','—')
    b.metric('Sometimes Flagged','—')
    c.metric('Never Flagged','—')
    section('Screening Map')
    st.warning('Not yet available: screening results keyed by Hexagon ID.')
    section('Planning Handoff')
    st.write('Once verified screening results arrive, this section will explain one real flagged hexagon, its contributing factors, and limitations.')

elif page == 'Model Results':
    st.header('Spatial Modeling Results')
    st.info('Awaiting final team model predictions and validation metrics.')
    section('Observed vs. Predicted Heat')
    st.warning('Prediction values by Hexagon ID have not yet been supplied.')
    section('Model Diagnostics')
    st.write('Final validation metrics and model assumptions will be shown here after verification.')

st.divider()
st.caption('Academic research prototype · Original heat and canopy data shown for exploratory analysis. Screening and model results remain pending team verification.')
