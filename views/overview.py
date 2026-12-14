import streamlit as st, pandas as pd
from lib import *
facts, kpi, adm, geo = load(); sel = st.session_state["sel"]; r = row(kpi, sel["area"])
page_header(f"Agricultural Census 2024 — {scope_label(sel)}", sel, "7th Agricultural Census (Integrated Digital Count) · farms, land, crops, livestock and machinery")
kpi_cards([
    ("Farms", fmt(r.farms), "Private farms counted", "🏡"),
    ("Farm area", fmt(r.farm_area), "acres", "🗺️"),
    ("Cultivated area", fmt(r.cultivated_area), "acres · net sown + current fallow", "🌱"),
    ("Cropped area", fmt(r.cropped_area), "acres · Kharif + Rabi + orchards", "🌾"),
    ("Avg farm size", f"{r.avg_farm_size:.1f} ac", "farm area ÷ farms", "📐"),
    ("Irrigated share", pct(r.irrigated_pct), "of cultivated area", "💧"),
    ("Livestock", fmt(r.livestock_total), "heads, all species", "🐄"),
    ("Tractors", fmt(r.tractors), f"{r.tractors_per_1000_acres:.1f} per 1,000 cultivated acres", "🚜"),
], trend=True)
section("Where is it?", "pick an indicator — map and ranking update together")
IND = {"Number of farms": "farms", "Farm area (acres)": "farm_area", "Cultivated area (acres)": "cultivated_area",
       "Cropped area (acres)": "cropped_area", "Average farm size (acres)": "avg_farm_size", "Cropping intensity (%)": "cropping_intensity",
       "Irrigated share of cultivated area (%)": "irrigated_pct", "Wheat area (acres)": "wheat_area", "Rice area (acres)": "rice_area",
       "Cotton area (acres)": "cotton_area", "Sugarcane area (acres)": "sugarcane_area", "Maize area (acres)": "maize_area",
       "Cattle": "cattle", "Buffaloes": "buffaloes", "Goats": "goats", "Sheep": "sheep", "Tractors": "tractors", "Tubewells": "tubewells",
       "Female-operated farms (%)": "female_farm_pct", "Tunnel-farming farms": "tunnel_farms"}
with sticky_bar("ov"):
    c1, c2 = st.columns([2, 3])
    with c1: lab = st.selectbox("Indicator", list(IND), index=0)
    col = IND[lab]
    with c2: col, suf = norm_picker(col, "ov_norm")
lab = lab + suf
c1, c2 = st.columns([3, 2])
with c1:
    map_or_note(district_frame(sel, kpi), col, f"{lab} by district", lab, sel)
with c2:
    show(compare_chart(sel, kpi, col, lab))
st.caption("Keamari is drawn together with Karachi West (no separate boundary); Cholistan Area appears in tables only. Boundaries: OCHA/HDX.")
section("Farm size structure", "how farms and land are split across size classes")
fs = get(facts, "1.1", area=sel["area"]); fs = fs[fs.category != "TOTAL"]
p = fs.pivot_table(index="category", columns="measure", values="value", aggfunc="first", observed=True)
order = ["UNDER 1.0", "1.0 TO UNDER 2.5", "2.5 TO UNDER 5.0", "5.0 TO UNDER 7.5", "7.5 TO UNDER 12.5", "12.5 TO UNDER 25.0", "25.0 TO UNDER 50.0", "50.0 TO UNDER 100.0", "100.0 AND ABOVE"]
p = p.reindex([o for o in order if o in p.index])
lbl = [o.replace(" TO UNDER ", "–").replace(".0", "").replace(" AND ABOVE", "+").replace("UNDER ", "<") + " ac" for o in p.index]
tf, ta = p["NUMBER OF FARMS | TOTAL"], p["FARM AREA | TOTAL"]
d = pd.DataFrame({"size": lbl, "farms_pct": (tf / tf.sum() * 100).values, "area_pct": (ta / ta.sum() * 100).values, "farms": tf.values, "area": ta.values})
c1, c2 = st.columns(2)
with c1: show(vbar(d["size"], d.farms_pct, "Share of farms (%)", None, text_fmt=lambda v: f"{v:.1f}%"))
with c2: show(vbar(d["size"], d.area_pct, "Share of farm area (%)", None, text_fmt=lambda v: f"{v:.1f}%", colors="#e9822b"))
insight(f"Farms under 5 acres are <b>{d.farms_pct.iloc[:3].sum():.0f}%</b> of all farms but hold only <b>{d.area_pct.iloc[:3].sum():.0f}%</b> of farm area in {scope_label(sel)}.")
table_toggle(d.rename(columns={"size": "Farm size", "farms": "Farms", "area": "Farm area (acres)", "farms_pct": "% of farms", "area_pct": "% of area"}).round(1), "t_fs")
