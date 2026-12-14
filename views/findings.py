import streamlit as st, pandas as pd
from lib import *
from findings import build, leaders
facts, kpi, adm, geo = load(); sel = st.session_state["sel"]; r = row(kpi, sel["area"])
page_header(f"Key Findings — {scope_label(sel)}", sel, "The headline story of the 2024 Agricultural Census, generated from the data for the area you select")
kpi_cards([
    ("Farms", fmt(r.farms), f"avg {r.avg_farm_size:.1f} acres", "🏡"),
    ("Cultivated area", fmt(r.cultivated_area), f"acres · {pct(r.irrigated_pct, 0)} irrigated", "🌱"),
    ("Livestock", fmt(r.livestock_total), "animals", "🐄"),
    ("Tractors", fmt(r.tractors), f"{r.tractors_per_1000_acres:.1f} per 1,000 acres", "🚜"),
])
section("What the census says", f"about {scope_label(sel)}")
F = build(sel)
html = '<div class="fgrid">'
for i, (ic, t, txt) in enumerate(F):
    html += f'<div class="fcard"><div class="fhead"><span class="fico" style="background:{GRADS[i % len(GRADS)]}">{ic}</span><span class="ft">{t}</span></div><div class="fx">{txt}</div></div>'
st.markdown(html + "</div>", unsafe_allow_html=True)
L = leaders(sel)
if L:
    section("District standouts", f"in {short(sel['division']) + ' Division' if sel['level'] == 'District' else scope_label(sel)}")
    html = '<div class="lgrid">'
    for ic, t, who, val in L:
        html += f'<div class="lcard"><div class="lt">{ic} {t}</div><div class="lw">{who}</div><div class="lv">{val}</div></div>'
    st.markdown(html + "</div>", unsafe_allow_html=True)
par = parent_of(sel)
if par:
    section("How it compares", f"{scope_label(sel)} vs {short(par)}" + ("" if par == "Pakistan" else " and Pakistan"))
    p = row(kpi, par); pk = row(kpi, "Pakistan")
    IND = [("Average farm size (acres)", "avg_farm_size"), ("Farms under 5 acres (%)", "small_farm_pct"), ("Land inequality (Gini)", "gini"), ("Irrigated share (%)", "irrigated_pct"),
           ("Cropping intensity (%)", "cropping_intensity"), ("Wheat share of cropped area (%)", "share_wheat"), ("Cattle + buffaloes per 100 cultivated acres", "large_animals_per_100ac"),
           ("Tractors per 1,000 cultivated acres", "tractors_per_1000_acres"), ("Solar tubewells (%)", "solar_tw_pct"), ("Deep tubewells, >150 ft (%)", "deep_tw_pct"),
           ("Female-operated farms (%)", "female_farm_pct"), ("Tenant farms (%)", "tenant_pct")]
    rows = []
    for lab, c in IND:
        f = fmt_for(c); rr = {"Indicator": lab, scope_label(sel): f(r[c]), short(par): f(p[c])}
        if par != "Pakistan": rr["Pakistan"] = f(pk[c])
        rows.append(rr)
    with st.container(border=True):
        st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True, height=(len(rows) + 1) * 35 + 4)
from report import findings_pdf
st.download_button("⬇️ Download these findings as PDF", findings_pdf(sel), f"Key_Findings_{scope_label(sel).replace(' ', '_')}.pdf", "application/pdf", type="primary")
