import streamlit as st, pandas as pd, re
from lib import *
facts, kpi, adm, geo = load(); sel = st.session_state["sel"]; r = row(kpi, sel["area"])
page_header(f"Irrigation — {scope_label(sel)}", sel, "How cultivated land gets water, and what powers the tubewells")
SRC = {"Canal only": "CANAL ONLY", "Canal + tubewell": "CANAL AND TUBEWELL", "Tubewell only": "TUBEWELL ONLY", "Tank/bandat": "TANK / BANDAT ONLY",
       "Spring/rodkohi": "SPRING / RODKOHI ONLY", "Karez": "KAREZ ONLY", "Sprinkler/drip/pivot": "SPRINKLER /DRIP / CENTRAL PIVOT", "Unspecified": "UNSPECIFIED SOURCES"}
@st.cache_data
def src_table():
    x = facts[(facts.tid == "4.2") & (facts.category == "TOTAL")]
    norm = x.measure.astype(str).str.replace(r"[^A-Z]", "", regex=True)
    return pd.DataFrame({k: x[norm.str.endswith(re.sub(r"[^A-Z]", "", v))].groupby("admin", observed=True).value.first() for k, v in SRC.items()})
S = src_table()
kpi_cards([
    ("Irrigated share", pct(r.irrigated_pct), f"{fmt(r.irrigated_area)} acres actually irrigated", "💧"),
    ("Not irrigated", fmt(r.not_irrigated_area), "acres (barani, sailaba etc.)", "🌵"),
    ("Tubewells", fmt(r.tubewells), f"+ {fmt(r.lift_pumps)} lift pumps", "🛢️"),
    ("Solar tubewells", pct(r.solar_tw_pct), f"{fmt(r.tw_solar)} solar-powered", "☀️"),
])
section("Sources of irrigation", "acres actually irrigated, by source")
c1, c2 = st.columns([2, 3])
with c1:
    me = S.loc[sel["area"]] if sel["area"] in S.index else pd.Series(dtype=float)
    d = me.rename_axis("source").reset_index(name="acres").dropna(); d = d[d.acres > 0]
    show(hbar(d, "acres", "source", f"Irrigated area by source (acres)", "Acres"))
with c2:
    ch = children(sel, kpi) if sel["level"] != "Province" else kpi[(kpi.level == "Division") & (kpi.province == sel["province"])]
    if ch.empty: ch = kpi[kpi.level == "Province"]
    cs = S.reindex(ch.admin).reset_index().rename(columns={"index": "admin"})
    keep = [k for k in SRC if cs[k].fillna(0).sum() > 0][:5]
    other = [k for k in SRC if k not in keep]
    if other: cs["Other sources"] = cs[other].sum(axis=1); keep = keep + ["Other sources"]
    show(stacked(cs, "admin", keep, keep, "Mix of irrigation sources (% of irrigated area)"))
section("Irrigation coverage by district")
map_or_note(district_frame(sel, kpi), "irrigated_pct", "Irrigated share of cultivated area (%)", "Irrigated", sel)
section("Tubewells by power source", "share of tubewells")
ch2 = ch.copy(); ch2["tw_other"] = ch2.tubewells - ch2[["tw_electric", "tw_solar", "tw_diesel"]].sum(axis=1)
show(stacked(ch2, "admin", ["tw_electric", "tw_diesel", "tw_solar", "tw_other"], ["Electric", "Diesel", "Solar", "Petrol/other"], "Tubewells by operating power"))
table_toggle(cs.round(0), "t_irr")
