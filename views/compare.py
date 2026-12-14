import streamlit as st, pandas as pd, numpy as np
from lib import *
facts, kpi, adm, geo = load(); sel = st.session_state["sel"]
page_header("Compare Areas", sel, "Put any two provinces, divisions or districts side by side")
units = kpi[kpi.level.isin(["Pakistan", "Province", "Division", "District"])].copy()
order = {"Pakistan": 0, "Province": 1, "Division": 2, "District": 3}
units["o"] = units.level.map(order); units = units.sort_values(["o", "province", "admin"])
lab = lambda a: (lambda r: "Pakistan" if r.level == "Pakistan" else f"{short(a)} · {r.level}" + ("" if r.level == "Province" else f" ({r.province})"))(units.set_index("admin").loc[a])
opts = units.admin.tolist()
default_a = sel["area"] if sel["area"] in opts else "Pakistan"
with sticky_bar("cmp"):
    c1, c2 = st.columns(2)
    A = c1.selectbox("Area A", opts, index=opts.index(default_a), format_func=lab, key="cmpA")
    B = c2.selectbox("Area B", opts, index=opts.index("Sindh" if A != "Sindh" else "Punjab"), format_func=lab, key="cmpB")
ra, rb = row(kpi, A), row(kpi, B); na, nb = short(A), short(B)
if A == B: note("Pick two different areas.")
html = '<div class="cmpgrid">'
for side, r_, n in [("a", ra, na), ("b", rb, nb)]:
    html += f'<div class="cmpcard {side}"><div class="cn">{n}</div><div class="cs">{r_.level}{"" if r_.level in ("Pakistan","Province") else " · " + r_.province}</div><div class="cm"><span><b>{fmt(r_.farms)}</b> farms</span><span><b>{fmt(r_.cultivated_area)}</b> cultivated acres</span><span><b>{fmt(r_.livestock_total)}</b> animals</span><span><b>{fmt(r_.tractors)}</b> tractors</span></div></div>'
st.markdown(html + "</div>", unsafe_allow_html=True)
section("Structure and practice", "rates and shares — fair to compare across areas of different size")
RATES = [("Farms under 5 acres", "small_farm_pct"), ("Land held by farms ≥25 acres", "large_farm_area_pct"), ("Irrigated share of cultivated area", "irrigated_pct"),
         ("Uncultivated share of farm area", "uncult_pct"), ("Owner-operated farms", "owner_pct"), ("Tenant farms", "tenant_pct"), ("Fragmented farms", "fragmented_pct"),
         ("Solar tubewells", "solar_tw_pct"), ("Tubewells installed deeper than 150 ft", "deep_tw_pct")]
d = pd.DataFrame({"ind": [x[0] for x in RATES], "A": [ra[c] for _, c in RATES], "B": [rb[c] for _, c in RATES]})
show(grouped_hbar(d, "ind", ["A", "B"], [na, nb], "Key shares (%)"))
section("Crop mix", "share of cropped area (%)")
crops = ["wheat", "rice", "cotton", "sugarcane", "maize", "fodder", "vegetables", "orchards", "oilseeds", "pulses"]
cm = pd.DataFrame({"ind": [c.title() for c in crops], "A": [ra.get("share_" + c) for c in crops], "B": [rb.get("share_" + c) for c in crops]}).fillna(0)
cm = cm[(cm.A > 0) | (cm.B > 0)]
c1, c2 = st.columns(2)
with c1: show(grouped_hbar(cm, "ind", ["A", "B"], [na, nb], "Crop mix (% of cropped area)"))
with c2:
    sp = ["cattle", "buffaloes", "goats", "sheep", "camels", "asses"]
    lv = pd.DataFrame({"ind": [s.title() for s in sp], "A": [ra[s] / ra.livestock_total * 100 for s in sp], "B": [rb[s] / rb.livestock_total * 100 for s in sp]})
    show(grouped_hbar(lv, "ind", ["A", "B"], [na, nb], "Livestock mix (% of all animals)"))
section("Side-by-side table", "B compared with A")
IND = [("Farms", "farms", False), ("Farm area (acres)", "farm_area", False), ("Cultivated area (acres)", "cultivated_area", False), ("Cropped area (acres)", "cropped_area", False),
       ("Average farm size (acres)", "avg_farm_size", True), ("Land inequality (Gini)", "gini", True), ("Cropping intensity (%)", "cropping_intensity", True),
       ("Irrigated share (%)", "irrigated_pct", True), ("Wheat area (acres)", "wheat_area", False), ("Rice area (acres)", "rice_area", False), ("Cotton area (acres)", "cotton_area", False),
       ("Sugarcane area (acres)", "sugarcane_area", False), ("Livestock (animals)", "livestock_total", False), ("Cattle + buffaloes per 100 cultivated acres", "large_animals_per_100ac", True),
       ("Tractors", "tractors", False), ("Tractors per 1,000 cultivated acres", "tractors_per_1000_acres", True), ("Tubewells", "tubewells", False),
       ("Solar tubewells (%)", "solar_tw_pct", True), ("Female-operated farms (%)", "female_farm_pct", True)]
rows = []
for l, c, is_r in IND:
    a, b = ra[c], rb[c]; f = fmt_for(c)
    if pd.isna(a) or pd.isna(b): diff = "–"
    elif is_r: diff = f"{b - a:+.1f}" + (" pts" if c.endswith("pct") or c in ("cropping_intensity",) else "")
    else: diff = f"{b / a:.2f}× A" if a else "–"
    rows.append({"Indicator": l, na: f(a), nb: f(b), "Difference (B vs A)": diff})
with st.container(border=True):
    st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True, height=(len(rows) + 1) * 35 + 4)
st.download_button("⬇️ Download comparison (CSV)", pd.DataFrame(rows).to_csv(index=False).encode(), f"compare_{na}_vs_{nb}.csv".replace(" ", "_"), "text/csv")
