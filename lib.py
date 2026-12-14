import json, os
import pandas as pd, numpy as np, streamlit as st, plotly.express as px, plotly.graph_objects as go

DATA = os.path.join(os.path.dirname(__file__), "data")
# categorical slots (validated reference palette, fixed order) for multi-part charts
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
# single-series bars: brand green; maps: warm light→dark red ramp
MAIN = "#1b7f5b"
MAP_SCALE = ["#fff5f0", "#fee0d2", "#fcbba1", "#fc9272", "#fb6a4a", "#ef3b2c", "#cb181d", "#99000d"]
TEXT = "#1f2a24"; TEXT2 = "#5b6b63"; GRID = "#edf0ee"
MAP_KEY = {"Keamari District": "Karachi West District"}  # Keamari has no separate polygon; shown with Karachi West
RATE_COLS = {"avg_farm_size", "cropping_intensity", "irrigated_pct", "female_farm_pct", "tractors_per_1000_acres", "solar_tw_pct", "uncult_pct", "share_pct"}
PCT_COLS = {"irrigated_pct", "female_farm_pct", "cropping_intensity", "solar_tw_pct", "uncult_pct", "share_pct"}

CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"], .stMarkdown, .stText, button, input, select { font-family: 'Inter', sans-serif; }
.stApp { background: #f4f7f5; }
.block-container { padding-top: 4rem; padding-bottom: 3rem; max-width: 1440px; }
/* sidebar */
section[data-testid="stSidebar"] { background: linear-gradient(180deg, #0b3b2c 0%, #12553f 60%, #176b4f 100%); }
section[data-testid="stSidebar"] .stMarkdown, section[data-testid="stSidebar"] .stMarkdown * { color: #e9f5ef; }
section[data-testid="stSidebar"] [data-testid="stSidebarCollapseButton"] svg, section[data-testid="stSidebar"] button svg { color:#e9f5ef; fill:#e9f5ef; }
section[data-testid="stSidebar"] [data-testid="stSidebarNav"] a { border-radius: 10px; margin: 2px 6px; }
section[data-testid="stSidebar"] [data-testid="stSidebarNav"] a:hover { background: rgba(255,255,255,.10); }
section[data-testid="stSidebar"] [data-testid="stSidebarNav"] a[aria-current="page"] { background: rgba(255,255,255,.18); }
section[data-testid="stSidebar"] [data-baseweb="select"] > div { background: #ffffff; border: 0; border-radius: 10px; }
section[data-testid="stSidebar"] [data-baseweb="select"] * { color: #12241c !important; -webkit-text-fill-color: #12241c !important; opacity: 1 !important; }
section[data-testid="stSidebar"] [data-baseweb="select"] svg { fill: #12241c; }
section[data-testid="stSidebar"] label p { color: #cfe9dc !important; font-weight: 600; font-size: 13px; }
header[data-testid="stHeader"] { background: #f4f7f5; }
/* sticky filter bar: stays under the header while scrolling; content scrolls beneath it */
div[data-testid="stLayoutWrapper"]:has(> div[class*="st-key-stickybar"]) { position: sticky; top: 3.75rem; z-index: 1000; }
div[class*="st-key-stickybar"] > div { gap: 0.35rem; }
div[class*="st-key-stickybar"] { background: rgba(255,255,255,.97); backdrop-filter: blur(8px);
  border: 1px solid #e3e9e5; border-radius: 14px; padding: 8px 16px 4px 16px; box-shadow: 0 8px 20px rgba(16,40,30,.10); margin-bottom: 6px; }
div[class*="st-key-stickybar"] [data-testid="stWidgetLabel"] p { font-size: 12px; font-weight: 700; color: #5b6b63; text-transform: uppercase; letter-spacing: .4px; }
div[class*="st-key-stickybar"] .stRadio > div { gap: 0.2rem 1rem; }
div[class*="st-key-stickybar"] [data-testid="stButtonGroup"] button { border-radius: 999px !important; padding: 2px 14px; }
div[class*="st-key-stickybar"] [data-testid="stButtonGroup"] { gap: 6px; flex-wrap: wrap; }
.stPlotlyChart, .stPlotlyChart * { z-index: auto; }
.maplibregl-map, .maplibregl-canvas-container, .js-plotly-plot .plotly .modebar { z-index: 1 !important; }
.js-plotly-plot .svg-container:has(.maplibregl-map) > svg.main-svg:last-of-type { z-index: 5 !important; pointer-events: none; }
.js-plotly-plot .plotly .modebar { z-index: 6 !important; }
section[data-testid="stSidebar"] [data-testid="stSidebarNav"] span { color: #e9f5ef !important; font-weight: 500; }
section[data-testid="stSidebar"] [data-testid="stSidebarNav"] a[aria-current="page"] span { font-weight: 700; color: #ffffff !important; }
section[data-testid="stSidebar"] [data-testid="stSidebarNavSeparator"] { border-color: rgba(255,255,255,.18); }
[data-testid="stSidebarHeader"] img, [data-testid="stLogo"] { height: 46px !important; max-height: 46px !important; width: auto !important; max-width: 205px !important; }
section[data-testid="stSidebar"] hr { border-color: rgba(255,255,255,.18); }
.sb-brand { display:flex; align-items:center; gap:10px; padding: 4px 4px 14px 4px; }
.sb-brand .logo { width:40px; height:40px; border-radius:12px; background: linear-gradient(135deg,#f6c445,#e9822b); display:flex; align-items:center; justify-content:center; font-size:22px; }
.sb-brand .t1 { font-weight:800; font-size:15px; line-height:1.1; color:#fff; }
.sb-brand .t2 { font-size:11.5px; opacity:.8; }
.sb-foot { font-size: 11.5px; opacity: .75; line-height: 1.45; margin-top: 10px; }
/* hero */
.hero { background: radial-gradient(1200px 300px at 85% -40%, rgba(246,196,69,.35), transparent 60%), linear-gradient(120deg, #0b3b2c 0%, #14614a 55%, #1b7f5b 100%);
        border-radius: 18px; padding: 26px 30px; color: #fff; margin-bottom: 18px; box-shadow: 0 10px 28px rgba(11,59,44,.22); position: relative; overflow: hidden; }
.hero { padding-right: 250px; }
.hero-logo { position:absolute; right:26px; top:50%; transform: translateY(-50%); width: 200px; opacity: .97; }
@media (max-width: 900px) { .hero { padding-right: 30px; } .hero-logo { position: static; transform: none; width: 150px; margin-bottom: 10px; display:block; } }
.sb-gpda { display:flex; flex-direction:column; align-items:flex-start; gap:6px; margin-top:14px; padding-top:12px; border-top:1px solid rgba(255,255,255,.18); }
.sb-gpda img { width: 150px; } .sb-gpda span { font-size: 11px; opacity: .75; }
.hero h1 { color:#fff !important; font-size: 30px !important; font-weight: 800 !important; margin: 0 0 6px 0; padding: 0; letter-spacing: -.3px; }
.hero p { margin: 0; opacity: .88; font-size: 14.5px; }
.pill { display:inline-block; padding: 5px 12px; border-radius: 999px; font-size: 12.5px; font-weight: 600; margin: 12px 8px 0 0;
        background: rgba(255,255,255,.14); border: 1px solid rgba(255,255,255,.25); color:#fff; }
.pill.gold { background: #f6c445; color: #3b2a00; border-color: #f6c445; }
/* section titles */
.sec { display:flex; align-items:center; gap:10px; margin: 26px 0 10px 0; }
.sec .bar { width:6px; height:24px; border-radius:4px; background: linear-gradient(180deg,#1b7f5b,#f6c445); }
.sec .tt { font-size: 19px; font-weight: 750; color: #12241c; }
.sec .cap { font-size: 13px; color: #5b6b63; margin-left: 4px; }
/* KPI cards */
.kgrid { display:grid; grid-template-columns: repeat(4, minmax(0,1fr)); gap: 14px; margin: 4px 0 8px 0; }
@media (max-width: 1100px) { .kgrid { grid-template-columns: repeat(2, minmax(0,1fr)); } }
.kcard { position:relative; background:#fff; border-radius:16px; padding:16px 18px 14px 18px; box-shadow: 0 2px 10px rgba(16,40,30,.07); border:1px solid #e6ece8;
         overflow:hidden; transition: transform .15s ease, box-shadow .15s ease; }
.kcard:hover { transform: translateY(-2px); box-shadow: 0 10px 22px rgba(16,40,30,.12); }
.kcard:before { content:""; position:absolute; left:0; top:0; right:0; height:4px; background: var(--g); }
.kcard .row1 { display:flex; align-items:center; justify-content:space-between; }
.kcard .lab { font-size:12px; font-weight:700; color:#5b6b63; text-transform:uppercase; letter-spacing:.5px; }
.kcard .ico { width:38px; height:38px; border-radius:11px; display:flex; align-items:center; justify-content:center; font-size:19px; background: var(--g); box-shadow: 0 4px 10px rgba(0,0,0,.12); }
.kcard .val { font-size: 28px; font-weight: 800; color: #12241c; margin-top: 6px; letter-spacing: -.5px; }
.kcard .sub { font-size: 12.5px; color: #6b7a72; margin-top: 2px; min-height: 18px; }
.kcard .tchip { display:inline-block; margin-top:8px; font-size:11.5px; font-weight:700; padding:3px 9px; border-radius:999px; }
.kcard .tchip.up { background:#e6f4ec; color:#13734d; } .kcard .tchip.down { background:#fdecea; color:#b3261e; }
.kcard .tchip .was { font-weight:500; opacity:.8; }
/* chart containers */
div[data-testid="stVerticalBlock"]:has(> div[data-testid="stElementContainer"] .stPlotlyChart),
div[data-testid="stVerticalBlock"]:has(> div[data-testid="stElementContainer"] [data-testid="stDataFrame"]),
div[data-testid="stVerticalBlock"]:has(> div[data-testid="stElementContainer"] .about-body) {
  background:#fff; border-radius:16px !important; border:1px solid #e6ece8 !important; box-shadow: 0 2px 12px rgba(16,40,30,.06); }
div[data-testid="stExpander"] { background:#fff; border-radius: 12px; }
.note { background:#fff8e6; border:1px solid #f6dfa0; color:#5a4300; padding:10px 14px; border-radius:12px; font-size:13.5px; }
.insight { background: linear-gradient(90deg,#eaf6f0,#ffffff); border-left:5px solid #1b7f5b; padding:12px 16px; border-radius:12px; font-size:14.5px; color:#12241c; }
[data-testid="stRadio"] label p { font-weight: 600; }
footer { visibility: hidden; }
.cmpgrid { display:grid; grid-template-columns: 1fr 1fr; gap:14px; margin: 6px 0 4px 0; }
.cmpcard { border-radius:16px; padding:16px 20px; color:#fff; box-shadow:0 6px 18px rgba(0,0,0,.12); }
.cmpcard.a { background: linear-gradient(135deg,#1d5fb8,#257de0); } .cmpcard.b { background: linear-gradient(135deg,#d85a1b,#f47230); }
.cmpcard .cn { font-size:24px; font-weight:800; } .cmpcard .cs { font-size:12.5px; opacity:.85; margin-bottom:10px; }
.cmpcard .cm { display:flex; flex-wrap:wrap; gap:8px 18px; font-size:13.5px; } .cmpcard .cm b { font-size:16px; }
.fgrid { display:grid; grid-template-columns: repeat(2, minmax(0,1fr)); gap:14px; }
@media (max-width: 1000px) { .fgrid { grid-template-columns: 1fr; } }
.fcard { background:#fff; border:1px solid #e6ece8; border-radius:16px; padding:16px 18px; box-shadow:0 2px 10px rgba(16,40,30,.06); }
.fhead { display:flex; align-items:center; gap:10px; margin-bottom:8px; }
.fico { width:34px; height:34px; border-radius:10px; display:flex; align-items:center; justify-content:center; font-size:17px; }
.ft { font-weight:750; font-size:15.5px; color:#12241c; }
.fx { font-size:14.2px; line-height:1.55; color:#2b3a33; }
.fx b { color:#0b3b2c; }
.lgrid { display:grid; grid-template-columns: repeat(4, minmax(0,1fr)); gap:12px; }
@media (max-width: 1100px) { .lgrid { grid-template-columns: repeat(2, minmax(0,1fr)); } }
.lcard { background: linear-gradient(135deg,#0b3b2c,#1b7f5b); color:#fff; border-radius:14px; padding:14px 16px; box-shadow:0 6px 16px rgba(11,59,44,.18); }
.lcard .lt { font-size:12px; opacity:.85; font-weight:600; text-transform:uppercase; letter-spacing:.4px; }
.lcard .lw { font-size:20px; font-weight:800; margin-top:6px; }
.lcard .lv { font-size:13px; color:#f6c445; font-weight:600; margin-top:2px; }
</style>
"""

GRADS = ["linear-gradient(135deg,#1b7f5b,#34b27b)", "linear-gradient(135deg,#e9822b,#f6c445)", "linear-gradient(135deg,#2563eb,#60a5fa)",
         "linear-gradient(135deg,#be123c,#fb7185)", "linear-gradient(135deg,#7c3aed,#a78bfa)", "linear-gradient(135deg,#0e7490,#22d3ee)",
         "linear-gradient(135deg,#a16207,#facc15)", "linear-gradient(135deg,#334155,#64748b)"]

@st.cache_data
def load():
    facts = pd.read_parquet(os.path.join(DATA, "facts.parquet"))
    kpi = pd.read_parquet(os.path.join(DATA, "kpi.parquet"))
    for c in ["cattle", "buffaloes", "goats", "sheep", "camels", "asses", "horses", "mules", "livestock_total", "tractors", "tubewells"]:
        kpi[c + "_per_100_farms"] = kpi[c] / kpi.farms * 100
        kpi[c + "_per_1000ac"] = kpi[c] / kpi.cultivated_area * 1000
    for c in ["tunnel_farms", "female_farms", "tenant_farms", "fragmented_farms"]:
        kpi[c + "_pct"] = kpi[c] / kpi.farms * 100
    adm = pd.read_parquet(os.path.join(DATA, "admin.parquet"))
    with open(os.path.join(DATA, "districts_map.geojson")) as f: geo = json.load(f)
    return facts, kpi, adm, geo

@st.cache_data
def load_trends():
    return pd.read_parquet(os.path.join(DATA, "trends.parquet"))

@st.cache_data
def load_series():
    return pd.read_parquet(os.path.join(DATA, "trends_series.parquet"))

@st.cache_data
def flags():
    f = pd.read_parquet(os.path.join(DATA, "flags.parquet"))
    return set(zip(f.admin, f.tid))

def short(name):
    return str(name).replace(" District", "").replace(" Division", "").replace(" Protected Area", " (PA)")

def fmt(v, dec=1):
    if v is None or (isinstance(v, float) and np.isnan(v)): return "–"
    a = abs(v)
    if a >= 1e6: return f"{v/1e6:,.{dec+1}f}M"
    if a >= 1e4: return f"{v/1e3:,.{dec}f}K"
    return f"{v:,.0f}" if a >= 100 else f"{v:,.{dec}f}"

def pct(v, dec=1): return "–" if v is None or pd.isna(v) else f"{v:.{dec}f}%"

def is_rate(col):
    return col in RATE_COLS or col.endswith(("_pct", "_per_100_farms", "_per_1000ac", "_per_farm", "_per_100ac")) or col.startswith("share_") or col in ("gini", "crop_diversity", "tw_per_1000_acres", "tractors_per_100_farms")

def fmt_for(col):
    if col in PCT_COLS or col.endswith("_pct") or col.startswith("share_"): return pct
    if col == "gini": return lambda v: "–" if pd.isna(v) else f"{v:.2f}"
    if is_rate(col): return lambda v: "–" if pd.isna(v) else (f"{v:,.0f}" if abs(v) >= 100 else f"{v:,.1f}")
    return fmt

# indicator -> alternative views (label, column, unit label)
NORMS = {
    "wheat_area": [("Acres", "wheat_area"), ("% of cropped area", "share_wheat")], "rice_area": [("Acres", "rice_area"), ("% of cropped area", "share_rice")],
    "cotton_area": [("Acres", "cotton_area"), ("% of cropped area", "share_cotton")], "sugarcane_area": [("Acres", "sugarcane_area"), ("% of cropped area", "share_sugarcane")],
    "maize_area": [("Acres", "maize_area"), ("% of cropped area", "share_maize")], "fodder_area": [("Acres", "fodder_area"), ("% of cropped area", "share_fodder")],
    "vegetable_area": [("Acres", "vegetable_area"), ("% of cropped area", "share_vegetables")], "oilseed_area": [("Acres", "oilseed_area"), ("% of cropped area", "share_oilseeds")],
    "tunnel_farms": [("Farms", "tunnel_farms"), ("% of all farms", "tunnel_farms_pct")], "female_farms": [("Farms", "female_farms"), ("% of all farms", "female_farms_pct")],
}
for _c in ["cattle", "buffaloes", "goats", "sheep", "camels", "asses", "horses", "mules", "livestock_total", "tractors", "tubewells"]:
    NORMS[_c] = [("Total", _c), ("Per 100 farms", _c + "_per_100_farms"), ("Per 1,000 cultivated acres", _c + "_per_1000ac")]

def norm_picker(col, key):
    """Radio to switch an indicator between total and per-unit views. Returns (column, suffix label)."""
    opts = NORMS.get(col)
    if not opts: return col, ""
    lab = st.segmented_control("View as", [o[0] for o in opts], default=opts[0][0], key=key) or opts[0][0]
    c = dict(opts)[lab]
    return c, ("" if c == col else f" — {lab.lower()}")

# ---------- layout pieces ----------
def inject_css(): st.markdown(CSS, unsafe_allow_html=True)

@st.cache_data
def gpda_logo_b64():
    import base64
    with open(os.path.join(DATA, "gpda_logo.png"), "rb") as f: return base64.b64encode(f.read()).decode()

def page_header(title, sel, subtitle):
    area = scope_label(sel)
    lvl = {"Pakistan": "National", "Province": "Province", "Division": "Division", "District": "District"}[sel["level"]]
    st.markdown(f"""<div class="hero"><img class="hero-logo" src="data:image/png;base64,{gpda_logo_b64()}" alt="Gallup Pakistan Digital Analytics"/>
      <h1>{title}</h1><p>{subtitle}</p>
      <span class="pill gold">📍 {area}</span><span class="pill">{lvl} view</span><span class="pill">Pakistan Agricultural Census 2024 Dashboard</span></div>""", unsafe_allow_html=True)

def section(title, cap=""):
    st.markdown(f'<div class="sec"><div class="bar"></div><div class="tt">{title}</div><div class="cap">{cap}</div></div>', unsafe_allow_html=True)

# ---------- previous-census comparison ----------
# Pakistan + provinces: PBS "at a glance" tables in the 2024 reports (trends.parquet).
# Districts, divisions and Islamabad: earlier census district reports (Agricultural Census 2010, Livestock Census 2006,
# Agricultural Machinery Census 2004), mapped to 2024 districts in trends_district.parquet. Where a district was split
# after the earlier census, the comparison is made on the old boundary (all 2024 districts carved out of it together).
TREND_AREAS = ("Pakistan", "Punjab", "Sindh", "Khyber Pakhtunkhwa", "Balochistan")
BIG_CHANGE = (-75, 300)
MIN_BASE = 100            # earlier-census values below this (acres / animals / machines) are too small for a % comparison   # % changes outside this range get a caution mark at district/division level

@st.cache_data
def load_dtrends():
    return pd.read_parquet(os.path.join(DATA, "trends_district.parquet"))

def _derive(d):
    """add average farm size and cropping intensity from their parts (same census year)"""
    d = d.set_index("item")
    out = []
    for item, num, den, mult in [("Average farm size (acres)", "Farm area (acres)", "Number of farms", 1),
                                 ("Cropping intensity (%)", "Cropped area (acres)", "Cultivated area (acres)", 100)]:
        if num in d.index and den in d.index and d.loc[den, "base"] > 0 and d.loc[den, "y2024"] > 0:
            r = d.loc[num].copy(); r["base"] = d.loc[num, "base"] / d.loc[den, "base"] * mult
            r["y2024"] = d.loc[num, "y2024"] / d.loc[den, "y2024"] * mult; r.name = item; out.append(r)
    d = pd.concat([d, pd.DataFrame(out)]) if out else d
    d["pct"] = np.where(d.base > 0, (d.y2024 - d.base) / d.base * 100, np.nan)
    return d.reset_index().rename(columns={"index": "item"})

@st.cache_data
def trend_table(level, area, province=None):
    """Previous-census vs 2024 for one selection. Returns (DataFrame[item, group, base_year, base, y2024, pct, note], notes, source)."""
    G = load_trends(); grp = G[G.area == "Pakistan"].set_index("item").group.to_dict()
    grp.update({"Irrigated area (acres)": "Land use"})
    if level == "Pakistan" or (level == "Province" and area in TREND_AREAS):
        d = G[G.area == area][["item", "group", "base_year", "base", "y2024", "pct", "note"]].dropna(subset=["base", "y2024"]).copy()
        notes = sorted({n for n in d.note.fillna("") if n})
        if area == "Punjab": notes.append("PBS's earlier Punjab figures include Islamabad, which is reported separately in 2024")
        return d, notes, "glance"
    T = load_dtrends(); adm = load()[2]
    if level == "Division":
        members = set(adm[(adm.level == "District") & (adm.division == area)].admin)
    else:
        members = {area}
    T = T.assign(_ds=T.districts_2024.str.split("; "))
    frames, notes = [], []
    for yr, g in T.groupby("base_year"):
        inside = g[g._ds.map(lambda s: set(s) <= members if level == "Division" else area in s)]
        if inside.empty: continue
        covered = set().union(*inside._ds)
        if level == "Division" and covered != members:
            gap = sorted(members - covered)
            if gap: notes.append(f"No {yr} comparison for the division as a whole: the {yr} census has no figures for " + ", ".join(short(x) for x in gap))
            else: notes.append(f"No {yr} comparison for the division as a whole: its old districts crossed today's division boundary")
            continue
        if level != "Division":
            r = inside.iloc[0]
            if r.n_districts > 1:
                notes.append(f"{yr} census figures are for the old {r.old_units.replace(', ', ' + ')} district, which is now {', '.join(short(x) for x in r._ds)} — compared on that old boundary")
        agg = inside.groupby("item", as_index=False)[["base", "y2024"]].sum()
        agg["base_year"] = int(yr); frames.append(agg)
    if not frames:
        return pd.DataFrame(columns=["item", "group", "base_year", "base", "y2024", "pct", "note"]), notes, "district"
    d = pd.concat([_derive(f) for f in frames], ignore_index=True)
    d = d[~((d.base < MIN_BASE) & ~d["item"].isin(["Average farm size (acres)", "Cropping intensity (%)"]))]   # too small to compare
    d["group"] = d["item"].map(grp).fillna("Other"); d["note"] = ""
    big = d[(d.pct < BIG_CHANGE[0]) | (d.pct > BIG_CHANGE[1])]
    if len(big):
        notes.append("⚠ Very large changes (" + ", ".join(f"{i.replace(' (acres)', '')} {p:+.0f}%" for i, p in zip(big["item"][:4], big.pct[:4])) +
                     ") can come from changes in census coverage or method (earlier censuses were sample-based) — check before quoting")
    return d, notes, "district"

def current_trends():
    sel = st.session_state.get("sel") or {}
    lvl, area = sel.get("level"), sel.get("area")
    if not lvl: return None, [], None
    d, notes, src = trend_table(lvl, area, sel.get("province"))
    return (d if len(d) else None), notes, src

def trend_area():
    """kept for compatibility: label of the area that has a previous-census comparison, else None"""
    d, _, _ = current_trends(); sel = st.session_state.get("sel") or {}
    return sel.get("area") if d is not None else None

_C = lambda *items: ("count", items)
_R = lambda item, unit: ("rate", item, unit)
_S = lambda num: ("share", num, "Number of farms")
CARD_TREND = {
    "farms": _C("Number of farms"), "number of farms": _C("Number of farms"),
    "farm area": _C("Farm area (acres)"), "cultivated area": _C("Cultivated area (acres)"), "cropped area": _C("Cropped area (acres)"),
    "avg farm size": _R("Average farm size (acres)", " ac"), "average farm size": _R("Average farm size (acres)", " ac"),
    "cropping intensity": _R("Cropping intensity (%)", "%"),
    "owner-operated": _S("Owner farms"), "tenant farms": _S("Tenant farms"), "fragmented farms": _S("Fragmented farms"),
    "wheat": _C("Wheat area (acres)"), "wheat area": _C("Wheat area (acres)"), "rice": _C("Rice area (acres)"), "rice area": _C("Rice area (acres)"),
    "cotton": _C("Cotton area (acres)"), "cotton area": _C("Cotton area (acres)"), "sugarcane": _C("Sugarcane area (acres)"), "sugarcane area": _C("Sugarcane area (acres)"),
    "maize": _C("Maize area (acres)"), "maize area": _C("Maize area (acres)"), "fodder area": _C("Fodder area (acres)"),
    "orchard area": _C("Orchard area (acres)"),
    "cattle": _C("Total cattle"), "buffaloes": _C("Total buffaloes"), "goats": _C("Total goats"), "sheep": _C("Total sheep"),
    "camels": _C("Camels"), "asses": _C("Asses"), "horses + mules": _C("Horses", "Mules"),
    "tractors": _C("Total tractors"), "tubewells": _C("Tubewells"), "lift pumps": _C("Lift pumps"),
}

def trend_chip(label):
    spec = CARD_TREND.get(str(label).strip().lower())
    if not spec: return ""
    d, _, src = current_trends()
    if d is None: return ""
    t = d.set_index("item")
    try:
        if spec[0] == "count":
            b = sum(t.loc[i, "base"] for i in spec[1]); n = sum(t.loc[i, "y2024"] for i in spec[1]); yr = int(t.loc[spec[1][0], "base_year"])
            if not (b > 0): return ""
            p = (n - b) / b * 100; up = p >= 0
            warn = " ⚠" if src == "district" and not (BIG_CHANGE[0] <= p <= BIG_CHANGE[1]) else ""
            txt = f"{'▲' if up else '▼'} {abs(p):.0f}% since {yr}{warn} <span class='was'>({fmt(b)})</span>"
        elif spec[0] == "rate":
            b, yr = t.loc[spec[1], "base"], int(t.loc[spec[1], "base_year"]); n = t.loc[spec[1], "y2024"]; up = n >= b
            txt = f"{'▲' if up else '▼'} was {b:.1f}{spec[2]} in {yr}" if b < 100 else f"{'▲' if up else '▼'} was {b:.0f}{spec[2]} in {yr}"
        else:
            b = t.loc[spec[1], "base"] / t.loc[spec[2], "base"] * 100; n = t.loc[spec[1], "y2024"] / t.loc[spec[2], "y2024"] * 100
            yr = int(t.loc[spec[1], "base_year"]); up = n >= b
            txt = f"{'▲' if up else '▼'} was {b:.1f}% in {yr}"
    except (KeyError, TypeError, ValueError, ZeroDivisionError):
        return ""
    return f'<div class="tchip {"up" if up else "down"}">{txt}</div>'

def kpi_cards(items, cols=4, trend=False):
    """items: (label, value, sub, icon). trend=True adds a 'since last census' chip where PBS gives a comparison."""
    html = '<div class="kgrid">'
    for i, it in enumerate(items):
        label, value, sub = it[0], it[1], it[2] or ""
        icon = it[3] if len(it) > 3 else "📊"
        chip = trend_chip(label) if trend else ""
        html += f'<div class="kcard" style="--g:{GRADS[i % len(GRADS)]}"><div class="row1"><div class="lab">{label}</div><div class="ico">{icon}</div></div><div class="val">{value}</div><div class="sub">{sub}</div>{chip}</div>'
    st.markdown(html + "</div>", unsafe_allow_html=True)

def then_now(groups, title, items=None, exclude=()):
    """Grouped bars: previous census vs 2024 for the current selection (any level where earlier figures exist)."""
    sel = st.session_state.get("sel") or {}
    d, notes, src = current_trends()
    if d is not None:
        d = d[d.group.isin(groups)]
        if items: d = d[d["item"].isin(items)].assign(_o=lambda x: x["item"].map({i: n for n, i in enumerate(items)})).sort_values("_o")
        d = d[~d["item"].isin(exclude)].dropna(subset=["base", "y2024"]).copy()
        d = d[~d["item"].isin(["Average farm size (acres)", "Cropping intensity (%)"])]
    if d is None or d.empty:
        land = bool({"Farms", "Tenure", "Land use", "Crops"} & set(groups))
        why = ("the Agricultural Census 2010 district tables for Balochistan are not available on the PBS website"
               if land and sel.get("province") == "Balochistan" else "the earlier census did not publish these figures for this area")
        note(f"{title}: no previous-census comparison here — {why}.")
        return
    yr = int(d.base_year.iloc[0]); lbl = short(sel.get("area", "Pakistan")) if sel.get("level") != "Pakistan" else "Pakistan"
    d["label"] = d["item"].str.replace(" (acres)", "", regex=False)
    if src == "district":
        d["label"] = [l + (" ⚠" if not (BIG_CHANGE[0] <= p <= BIG_CHANGE[1]) else "") for l, p in zip(d.label, d.pct)]
    fig = go.Figure()
    for c, n, colr in [("base", str(yr), "#b9c4be"), ("y2024", "2024", "#1b7f5b")]:
        fig.add_bar(y=d.label, x=d[c], name=n, orientation="h", marker=dict(color=colr, cornerradius=3),
                    text=[fmt(v) for v in d[c]], textposition="outside", textfont=dict(size=11, color=TEXT), cliponaxis=False,
                    customdata=d.pct, hovertemplate="%{y} — " + n + ": %{text}<br>Change: %{customdata:+.0f}%<extra></extra>")
    fig.update_layout(barmode="group", title=f"{title} — {yr} vs 2024 ({lbl})", bargap=0.25, bargroupgap=0.08)
    fig.update_xaxes(range=[0, np.nanmax(d[["base", "y2024"]].values) * 1.22], showticklabels=False, showgrid=False)
    fig.update_yaxes(autorange="reversed")
    show(style(fig, max(300, 52 * len(d) + 120)))
    src_txt = ("Source: PBS 2024 provincial/national reports (\"at a glance\" tables)." if src == "glance" else
               {2010: "Source: PBS Agricultural Census 2010 district tables", 2006: "Source: PBS Livestock Census 2006 district tables",
                2004: "Source: PBS Agricultural Machinery Census 2004 district tables"}.get(yr, "") + "; 2024 from the dashboard data.")
    big = d[~d.pct.between(*BIG_CHANGE)] if src == "district" else d.iloc[0:0]
    shown = [n for n in notes if (not n.startswith("⚠") and (str(yr) in n or src == "glance"))]
    for n_ in shown[:3]: note("ℹ️ " + n_ + ".")
    if len(big): note("⚠ Marked items changed by more than " + f"{BIG_CHANGE[1]}% or fell by more than {-BIG_CHANGE[0]}%" +
                      " — such swings can come from differences in census coverage or method (earlier censuses were sample-based); check before quoting.")
    st.caption(src_txt)

def show(fig, key=None):
    with st.container(border=True):
        st.plotly_chart(fig, width="stretch", key=key, config={"displaylogo": False, "modeBarButtonsToRemove": ["lasso2d", "select2d"]})

def insight(text): st.markdown(f'<div class="insight">💡 {text}</div>', unsafe_allow_html=True)
def note(text): st.markdown(f'<div class="note">{text}</div>', unsafe_allow_html=True)

# ---------- selection ----------
def sidebar_filters():
    facts, kpi, adm, geo = load()
    st.sidebar.markdown("**📍 Select area**")
    provs = ["All Pakistan", "Punjab", "Sindh", "Khyber Pakhtunkhwa", "Balochistan", "Islamabad"]
    qp = st.query_params
    if "_qp_loaded" not in st.session_state:          # restore a shared link once
        st.session_state["_qp_loaded"] = True
        qprov = qp.get("province")
        if qprov in provs:
            st.session_state["f_prov"] = qprov
            qdiv, qdist = qp.get("division"), qp.get("district")
            if qdiv and ((adm.level == "Division") & (adm.province == qprov) & (adm.admin == qdiv)).any(): st.session_state["f_div"] = qdiv
            if qdist and ((adm.level == "District") & (adm.province == qprov) & (adm.admin == qdist)).any(): st.session_state["f_dist"] = qdist
    D_ = adm[adm.level == "Division"].set_index("admin").province.to_dict()
    DD = adm[adm.level == "District"].set_index("admin")
    def _prov_changed():
        st.session_state["f_div"] = "All divisions"; st.session_state["f_dist"] = "All districts"
    def _div_changed():
        v = st.session_state.get("f_div")
        if v in D_: st.session_state["f_prov"] = D_[v]
        st.session_state["f_dist"] = "All districts"
    def _dist_changed():
        v = st.session_state.get("f_dist")
        if v in DD.index:
            st.session_state["f_prov"] = DD.province[v]; st.session_state["f_div"] = DD.division[v]
    p = st.sidebar.selectbox("Province", provs, key="f_prov", on_change=_prov_changed)
    allp = p == "All Pakistan"
    if p == "Islamabad":
        st.sidebar.selectbox("Division", ["— (Islamabad has no divisions)"], disabled=True, key="f_div_isl")
        st.sidebar.selectbox("District", ["— (Islamabad is one unit)"], disabled=True, key="f_dist_isl")
        d = dv = None
    else:
        divs = sorted(D_) if allp else adm[(adm.level == "Division") & (adm.province == p)].admin.tolist()
        dopts = ["All divisions"] + divs
        if st.session_state.get("f_div") not in dopts: st.session_state["f_div"] = "All divisions"
        dv = st.sidebar.selectbox("Division", dopts, key="f_div", on_change=_div_changed,
                                  format_func=lambda a: short(a) + (f"  ({short(D_[a])})" if allp and a in D_ else ""))
        if dv == "All divisions": dv = None
        m_ = pd.Series(True, index=DD.index)
        if not allp: m_ &= DD.province == p
        if dv: m_ &= DD.division == dv
        dl = DD[m_].index.tolist()
        topts = ["All districts"] + sorted(dl)
        if st.session_state.get("f_dist") not in topts: st.session_state["f_dist"] = "All districts"
        d = st.sidebar.selectbox("District", topts, key="f_dist", on_change=_dist_changed,
                                 format_func=lambda a: short(a) + (f"  ({short(DD.province[a])})" if allp and a in DD.index else ""))
        if d == "All districts": d = None
    area = d or dv or ("Pakistan" if p == "All Pakistan" else p)
    level = "District" if d else "Division" if dv else ("Pakistan" if p == "All Pakistan" else "Province")
    want = {"province": None if p == "All Pakistan" else p, "division": dv, "district": d}
    for k_, v_ in want.items():
        if v_ and st.query_params.get(k_) != v_: st.query_params[k_] = v_
        elif not v_ and k_ in st.query_params: del st.query_params[k_]
    st.sidebar.markdown('<div class="sb-foot">🔗 The page address keeps your selection — copy it to share this exact view.</div>', unsafe_allow_html=True)
    st.sidebar.markdown(f'<div class="sb-gpda"><span>Developed by</span><img src="data:image/png;base64,{gpda_logo_b64()}" alt="Gallup Pakistan Digital Analytics"/></div>', unsafe_allow_html=True)
    st.sidebar.markdown('<div class="sb-foot">Pakistan Agricultural Census 2024 Dashboard · Source: Pakistan Bureau of Statistics, 7th Agricultural Census 2024 (Integrated Digital Count). Areas in acres.</div>', unsafe_allow_html=True)
    return dict(area=area, level=level, province=None if p == "All Pakistan" else p, division=dv, district=d)

def scope_label(sel): return "Pakistan" if sel["level"] == "Pakistan" else short(sel["area"])

def children(sel, kpi):
    if sel["level"] == "Pakistan": return kpi[kpi.level == "Province"]
    if sel["level"] == "Province": return kpi[(kpi.level == "District") & (kpi.province == sel["province"])]
    return kpi[(kpi.level == "District") & (kpi.division == sel["division"])]

def row(kpi, area):
    r = kpi[kpi.admin == area]
    return r.iloc[0] if len(r) else None

def get(facts, tid, area=None, category=None, measure=None, contains=None):
    x = facts[facts.tid == tid]
    if area is not None: x = x[x.admin == area]
    if category is not None: x = x[x.category == category]
    if measure is not None: x = x[x.measure == measure]
    if contains is not None: x = x[x.measure.str.contains(contains, regex=False)]
    return x

def district_frame(sel, kpi):
    d = kpi[kpi.level == "District"]
    if sel["province"]: d = d[d.province == sel["province"]]
    if sel["division"]: d = d[d.division == sel["division"]]
    return d

# ---------- charts ----------
def style(fig, h=380, legend=True):
    fig.update_layout(height=h, margin=dict(l=8, r=16, t=48, b=60 if legend else 8), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(family="Inter, sans-serif", color=TEXT, size=12.5), hoverlabel=dict(bgcolor="white", font_color=TEXT, bordercolor="#d9e2dc"),
                      legend=dict(orientation="h", yanchor="top", y=-0.14, x=0, title=None) if legend else None,
                      showlegend=legend, bargap=0.28, title=dict(font=dict(size=15.5, color="#12241c"), x=0.01))
    fig.update_xaxes(gridcolor=GRID, zeroline=False, linecolor=GRID, tickfont_color=TEXT2, title_font_color=TEXT2)
    fig.update_yaxes(gridcolor=GRID, zeroline=False, linecolor=GRID, tickfont_color=TEXT2, title_font_color=TEXT2)
    return fig

def hbar(df, x, y, title, xlabel, h=None, color=MAIN, text_fmt=fmt, top=None):
    d = df[[y, x]].dropna().sort_values(x, ascending=True)
    if top: d = d.tail(top)
    d["lbl"] = d[x].map(text_fmt)
    fig = go.Figure(go.Bar(x=d[x], y=d[y].map(short), orientation="h", marker=dict(color=color, cornerradius=4), marker_line_width=0,
                           text=d.lbl, textposition="outside", cliponaxis=False, textfont=dict(color=TEXT, size=12),
                           hovertemplate="<b>%{y}</b><br>" + xlabel + ": %{customdata}<extra></extra>", customdata=d.lbl))
    fig.update_layout(title=title, xaxis_title=xlabel)
    mx = d[x].max() if len(d) else 1
    fig.update_xaxes(range=[0, mx * 1.22] if mx and mx > 0 else None, showticklabels=False, showgrid=False)
    return style(fig, h or max(270, 27 * len(d) + 90), legend=False)

def vbar(x, y, title, ytitle, text_fmt=fmt, colors=None, h=360):
    y = pd.Series(list(y), dtype=float)
    fig = go.Figure(go.Bar(x=list(x), y=y, marker=dict(color=colors or MAIN, cornerradius=4), text=[text_fmt(v) for v in y], textposition="outside",
                           textfont=dict(color=TEXT, size=12), cliponaxis=False, hovertemplate="%{x}: %{text}<extra></extra>"))
    fig.update_layout(title=title, yaxis_title=ytitle)
    mx = np.nanmax(y) if len(y) else 1
    fig.update_yaxes(range=[0, mx * 1.18] if mx and mx > 0 else None, showticklabels=False, showgrid=False)
    return style(fig, h, legend=False)

def stacked(df, ycol, parts, names, title, h=None, pct_mode=True):
    d = df[[ycol] + parts].dropna(how="all", subset=parts).copy()
    tot = d[parts].sum(axis=1).replace(0, np.nan)
    fig = go.Figure()
    for i, (p_, n) in enumerate(zip(parts, names)):
        share = d[p_] / tot * 100
        val = share if pct_mode else d[p_]
        lab = [(f"{s:.0f}%" if pct_mode else fmt(v)) if pd.notna(s) and s >= 8 else "" for s, v in zip(share, d[p_])]
        fig.add_bar(y=d[ycol].map(short), x=val, name=n, orientation="h", marker_color=SERIES[i % 8], marker_line_color="white", marker_line_width=2,
                    text=lab, textposition="inside", insidetextanchor="middle", textangle=0, textfont=dict(color="white", size=11.5),
                    customdata=np.stack([d[p_].map(fmt), share.round(1)], axis=-1),
                    hovertemplate="<b>%{y}</b><br>" + n + ": %{customdata[0]} (%{customdata[1]}%)<extra></extra>")
    fig.update_layout(barmode="stack", title=title, uniformtext=dict(minsize=9, mode="hide"))
    fig.update_xaxes(ticksuffix="%" if pct_mode else "", range=[0, 100] if pct_mode else None)
    fig = style(fig, h or max(310, 30 * len(d) + 150))
    fig.update_layout(legend=dict(orientation="h", yanchor="top", y=-0.12, x=0, traceorder="normal", title=None), margin=dict(b=60))
    return fig

def choropleth(kpi_d, col, title, label, fmt_fn=fmt, province=None):
    facts, kpi, adm, geo = load()
    d = kpi_d[["admin", col]].copy()
    d["key"] = d.admin.map(lambda a: MAP_KEY.get(a, a))
    d = d.groupby("key", as_index=False)[col].mean() if is_rate(col) else d.groupby("key", as_index=False)[col].sum(min_count=1)
    d["name"] = d.key.map(short); d["txt"] = d[col].map(fmt_fn)
    feats = [f for f in geo["features"] if (province is None or f["properties"]["province"] == province) and f["id"] in set(d.key)]
    g = {"type": "FeatureCollection", "features": feats}
    lons, lats = [], []
    for f_ in feats:
        for poly in f_["geometry"]["coordinates"]:
            for x_, y_ in poly[0]: lons.append(x_); lats.append(y_)
    if not lons: lons, lats = [60, 78], [23, 37]
    span = max(max(lons) - min(lons), (max(lats) - min(lats)) * 1.3)
    zoom = max(3.2, min(9, 8.6 - np.log2(max(span, 0.05)) - 0.35))
    vals = d[col].dropna()
    rng = [float(vals.min()), float(vals.quantile(0.95))] if len(vals) > 8 else None
    if rng and rng[1] <= rng[0]: rng = None
    fig = px.choropleth_map(d, geojson=g, locations="key", color=col, featureidkey="id", color_continuous_scale=MAP_SCALE, range_color=rng,
                            custom_data=["name", "txt"], map_style="white-bg",
                            center=dict(lon=(max(lons) + min(lons)) / 2, lat=(max(lats) + min(lats)) / 2), zoom=zoom, opacity=0.95)
    fig.update_traces(marker_line_color="#ffffff", marker_line_width=0.8,
                      hovertemplate="<b>%{customdata[0]}</b><br>" + label + ": %{customdata[1]}<extra></extra>")
    fig.update_layout(title=title, coloraxis_colorbar=dict(title=None, thickness=12, len=0.75, tickfont_color=TEXT2, outlinewidth=0))
    if rng and vals.max() > rng[1]:
        fig.add_annotation(text=f"Darkest colour = {fmt_fn(rng[1])} or more", xref="paper", yref="paper", x=0, y=0, showarrow=False, font=dict(size=11, color=TEXT2), xanchor="left")
    return style(fig, 540, legend=False)

def map_or_note(dist, col, title, label, sel, key=None):
    if dist.empty:
        note("Islamabad is reported as a single unit — no district map.")
        return
    show(choropleth(dist, col, title, label, fmt_for(col), sel["province"] if sel["province"] not in (None, "Islamabad") else None), key=key)

def compare_chart(sel, kpi, col, label, title=None, top=15):
    ff = fmt_for(col)
    if sel["level"] == "Pakistan":
        return hbar(kpi[kpi.level == "Province"], col, "admin", title or f"{label} by province", label, text_fmt=ff)
    d = district_frame(sel, kpi) if sel["level"] in ("Province", "Division") else children(sel, kpi)
    if d.empty: d = kpi[kpi.level == "Province"]
    return hbar(d, col, "admin", title or f"{label} — top {min(top, len(d))} districts", label, text_fmt=ff, top=top)

def table_toggle(df, key):
    with st.expander("📄 Show as table"):
        st.dataframe(df, width="stretch", hide_index=True, key=key)


CAT_COLORS = {"Wheat": "#d9a21b", "Rice": "#257de0", "Cotton": "#ee7fac", "Sugarcane": "#00b894", "Maize": "#f47230", "Orchards": "#008a17", "Vegetables": "#6a4ce2",
              "Fodder": "#8c6d1f", "Pulses": "#ec4647", "Oilseeds": "#7a8b99",
              "Rice–wheat belt": "#257de0", "Cotton–wheat belt": "#ee7fac", "Sugarcane belt": "#00b894", "Orchards & vegetables": "#008a17",
              "Rainfed (barani) mixed farming": "#f47230", "Fodder–livestock mixed": "#8c6d1f", "Irrigated wheat & mixed crops": "#d9a21b", "Not classified": "#c8cfcb"}

def cat_map(kpi_d, col, title, province=None, extra_hover=None):
    facts, kpi, adm, geo = load()
    d = kpi_d[["admin", col] + ([extra_hover] if extra_hover else [])].dropna(subset=[col]).copy()
    d = d[~d.admin.isin(MAP_KEY)]
    d["key"] = d.admin; d["name"] = d.key.map(short)
    d["info"] = d[extra_hover].map(lambda v: f"{v:.0f}% of cropped area") if extra_hover else ""
    feats = [f for f in geo["features"] if (province is None or f["properties"]["province"] == province) and f["id"] in set(d.key)]
    g = {"type": "FeatureCollection", "features": feats}
    lons = [x for f_ in feats for poly in f_["geometry"]["coordinates"] for x, y in poly[0]]
    lats = [y for f_ in feats for poly in f_["geometry"]["coordinates"] for x, y in poly[0]]
    if not lons: lons, lats = [60, 78], [23, 37]
    span = max(max(lons) - min(lons), (max(lats) - min(lats)) * 1.3)
    zoom = max(3.2, min(9, 8.6 - np.log2(max(span, 0.05)) - 0.35))
    cats = [c for c in CAT_COLORS if c in set(d[col])]
    fig = px.choropleth_map(d, geojson=g, locations="key", color=col, featureidkey="id", color_discrete_map=CAT_COLORS, category_orders={col: cats},
                            custom_data=["name", col, "info"], map_style="white-bg", zoom=zoom, opacity=0.95,
                            center=dict(lon=(max(lons) + min(lons)) / 2, lat=(max(lats) + min(lats)) / 2))
    fig.update_traces(marker_line_color="#ffffff", marker_line_width=0.8, hovertemplate="<b>%{customdata[0]}</b><br>%{customdata[1]}<br>%{customdata[2]}<extra></extra>")
    fig.update_layout(title=title, legend=dict(title=None, orientation="v", x=1.0, y=0.5, xanchor="left"))
    fig = style(fig, 560, legend=True)
    fig.update_layout(legend=dict(title=None, orientation="v", x=0.99, y=0.5, xanchor="left", yanchor="middle"))
    return fig

def grouped_hbar(df, ycol, cols, names, title, text_fmt=pct, h=None):
    fig = go.Figure()
    for i, (c, n) in enumerate(zip(cols, names)):
        fig.add_bar(y=df[ycol], x=df[c], name=n, orientation="h", marker=dict(color=[SERIES[0], SERIES[1]][i], cornerradius=3),
                    text=[text_fmt(v) for v in df[c]], textposition="outside", textfont=dict(size=11, color=TEXT), cliponaxis=False,
                    hovertemplate="%{y} — " + n + ": %{text}<extra></extra>")
    mx = np.nanmax(df[cols].values) if len(df) else 1
    fig.update_layout(barmode="group", title=title, bargap=0.25, bargroupgap=0.08)
    fig.update_xaxes(range=[0, mx * 1.25], showticklabels=False, showgrid=False)
    fig.update_yaxes(autorange="reversed")
    return style(fig, h or max(300, 46 * len(df) + 110))

IRR_SRC = {"Canal only": "CANAL ONLY", "Canal + tubewell": "CANAL AND TUBEWELL", "Tubewell only": "TUBEWELL ONLY", "Tank/bandat": "TANK / BANDAT ONLY",
           "Spring/rodkohi": "SPRING / RODKOHI ONLY", "Karez": "KAREZ ONLY", "Sprinkler/drip/pivot": "SPRINKLER /DRIP / CENTRAL PIVOT", "Unspecified": "UNSPECIFIED SOURCES"}
@st.cache_data
def irrigation_sources():
    import re
    facts = load()[0]
    x = facts[(facts.tid == "4.2") & (facts.category == "TOTAL")]
    norm = x.measure.astype(str).str.replace(r"[^A-Z]", "", regex=True)
    return pd.DataFrame({k: x[norm.str.endswith(re.sub(r"[^A-Z]", "", v))].groupby("admin", observed=True).value.first() for k, v in IRR_SRC.items()})

def parent_of(sel):
    """Next level up for comparison: district->province, division->province, province->Pakistan."""
    if sel["level"] in ("District", "Division"): return sel["province"]
    if sel["level"] == "Province": return "Pakistan"
    return None


def sticky_bar(key):
    """Container whose contents (filters) stay pinned under the header while the page scrolls."""
    return st.container(key=f"stickybar_{key}")
