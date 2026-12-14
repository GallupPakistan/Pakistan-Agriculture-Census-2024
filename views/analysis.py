import streamlit as st, pandas as pd, numpy as np
from lib import *
facts, kpi, adm, geo = load(); sel = st.session_state["sel"]; r = row(kpi, sel["area"])
page_header(f"Deep-dive Analysis — {scope_label(sel)}", sel, "Land inequality, groundwater stress, crop geography and farming systems")
dist = district_frame(sel, kpi); prov = sel["province"] if sel["province"] not in (None, "Islamabad") else None
TABS = ["⚖️ Land inequality", "💧 Groundwater stress", "🌾 Crop geography", "🧭 Farming systems"]
with sticky_bar("an"):
    tab = st.segmented_control("Analysis", TABS, default=TABS[0], key="an_tab") or TABS[0]
import contextlib
t1, t2, t3, t4 = [contextlib.nullcontext() if tab == t else None for t in TABS]
SIZE_ORDER = ["UNDER 1.0", "1.0 TO UNDER 2.5", "2.5 TO UNDER 5.0", "5.0 TO UNDER 7.5", "7.5 TO UNDER 12.5", "12.5 TO UNDER 25.0", "25.0 TO UNDER 50.0", "50.0 TO UNDER 100.0", "100.0 AND ABOVE"]
def lorenz(area):
    x = get(facts, "1.1", area=area); x = x[x.category.isin(SIZE_ORDER)]
    f = x[x.measure == "NUMBER OF FARMS | TOTAL"].set_index("category").value.reindex(SIZE_ORDER).fillna(0)
    a = x[x.measure == "FARM AREA | TOTAL"].set_index("category").value.reindex(SIZE_ORDER).fillna(0)
    return np.r_[0, f.cumsum() / f.sum() * 100], np.r_[0, a.cumsum() / a.sum() * 100]
if t1 is not None:
    kpi_cards([("Land inequality (Gini)", f"{r.gini:.2f}", "0 = equal, 1 = all land with one farm", "⚖️"),
               ("Farms under 5 acres", pct(r.small_farm_pct, 0), f"hold {pct(r.small_farm_area_pct, 0)} of farm area", "🏠"),
               ("Farms of 25+ acres", pct(r.large_farm_pct), f"hold {pct(r.large_farm_area_pct, 0)} of farm area", "🏰"),
               ("Average farm size", f"{r.avg_farm_size:.1f} ac", "farm area ÷ farms", "📐")])
    c1, c2 = st.columns([2, 3])
    with c1:
        fig = go.Figure()
        fig.add_scatter(x=[0, 100], y=[0, 100], mode="lines", line=dict(color="#b8c2bd", dash="dot", width=1.5), name="Perfect equality", hoverinfo="skip")
        for i, (ar, nm) in enumerate([(sel["area"], scope_label(sel))] + ([("Pakistan", "Pakistan")] if sel["area"] != "Pakistan" else [])):
            X, Y = lorenz(ar)
            fig.add_scatter(x=X, y=Y, mode="lines+markers", name=nm, line=dict(color=[SERIES[7], SERIES[0]][i], width=2.5), marker=dict(size=8),
                            hovertemplate="Smallest %{x:.0f}% of farms hold %{y:.1f}% of land<extra>" + nm + "</extra>")
        fig.update_layout(title="Lorenz curve of farm land", xaxis_title="Cumulative % of farms (small → large)", yaxis_title="Cumulative % of farm area")
        fig.update_xaxes(ticksuffix="%", range=[0, 100]); fig.update_yaxes(ticksuffix="%", range=[0, 100])
        show(style(fig, 500))
        st.caption("The further the curve bows below the dotted line, the more unequal the land distribution. Gini is approximated from the nine PBS farm-size classes.")
    with c2: map_or_note(dist, "gini", "Land inequality (Gini) by district", "Gini", sel)
    show(compare_chart(sel, kpi, "large_farm_area_pct", "Share of farm area held by farms ≥25 acres (%)", title="Where large farms hold the most land"))
if t2 is not None:
    kpi_cards([("Deeper than 150 ft", pct(r.deep_tw_pct, 0), "of tubewells at installation", "⬇️"),
               ("Deeper than 300 ft", pct(r.very_deep_tw_pct, 1), "of tubewells at installation", "🕳️"),
               ("Tubewells", fmt(r.tubewells), f"{r.tw_per_1000_acres:.0f} per 1,000 cultivated acres", "🛢️"),
               ("Solar-powered", pct(r.solar_tw_pct, 0), f"{fmt(r.tw_solar)} tubewells", "☀️")])
    c1, c2 = st.columns([3, 2])
    with c1: map_or_note(dist, "deep_tw_pct", "Tubewells installed where water table was deeper than 150 ft (%)", "Deeper than 150 ft", sel)
    with c2: show(compare_chart(sel, kpi, "deep_tw_pct", "Tubewells deeper than 150 ft (%)", title="Highest groundwater stress"))
    insight("Depth is recorded <b>at the time of installation</b>, so this shows how deep farmers have had to go for water — a proxy for groundwater stress, not a current water-table survey.")
    c1, c2 = st.columns(2)
    with c1: map_or_note(dist, "solar_tw_pct", "Solar share of tubewells (%)", "Solar", sel)
    with c2: map_or_note(dist, "tw_per_1000_acres", "Tubewells per 1,000 cultivated acres", "Tubewells per 1,000 ac", sel)
if t3 is not None:
    c1, c2 = st.columns([3, 2])
    with c1:
        if dist.empty: note("Islamabad is a single unit — no district map.")
        else: show(cat_map(dist, "dominant_crop", "Leading crop of each district (largest share of cropped area)", prov, "dominant_crop_share"))
    with c2:
        vc = dist.dominant_crop.value_counts().rename_axis("crop").reset_index(name="districts")
        show(hbar(vc, "districts", "crop", "Districts by leading crop", "Districts", color="#d9a21b"))
    c1, c2 = st.columns(2)
    with c1: map_or_note(dist, "crop_diversity", "Crop diversity (effective number of crops)", "Effective no. of crops", sel)
    with c2: show(compare_chart(sel, kpi, "cropping_intensity", "Cropping intensity (%)", title="Most intensively cropped"))
    st.caption("Crop diversity = 1 ÷ Σ(share²) of the main crops: 1 means a single crop; higher means a more varied crop mix. Leading crop excludes the PBS 'Other crops' group.")
if t4 is not None:
    c1, c2 = st.columns([3, 2])
    with c1:
        if dist.empty: note("Islamabad is a single unit — no district map.")
        else: show(cat_map(dist, "typology", "Farming systems of districts", prov))
    with c2:
        vc = dist.typology.value_counts().rename_axis("type").reset_index(name="districts")
        show(hbar(vc, "districts", "type", "Districts by farming system", "Districts", color="#7c3aed"))
    RULES = pd.DataFrame([
        ["Rainfed (barani) mixed farming", "Less than 50% of cultivated area actually irrigated"],
        ["Orchards & vegetables", "Orchards + vegetables ≥ 20% of cropped area"],
        ["Rice–wheat belt", "Rice ≥ 20% of cropped area"], ["Cotton–wheat belt", "Cotton ≥ 10% of cropped area"],
        ["Sugarcane belt", "Sugarcane ≥ 12% of cropped area"], ["Fodder–livestock mixed", "Fodder ≥ 18% of cropped area"],
        ["Irrigated wheat & mixed crops", "Irrigated districts not matching any rule above"]], columns=["Farming system", "Rule (first match applies, in this order)"])
    RULES["Districts"] = RULES["Farming system"].map(lambda t: ", ".join(sorted(short(a) for a in dist[dist.typology == t].admin)) or "–")
    with st.container(border=True):
        st.dataframe(RULES, width="stretch", hide_index=True)
    st.caption("A simple rule-based classification built from the census shares — meant for orientation, not an official PBS typology.")
