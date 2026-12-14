import streamlit as st, pandas as pd, numpy as np
from lib import *
facts, kpi, adm, geo = load(); sel = st.session_state["sel"]; r = row(kpi, sel["area"])
page_header(f"Fruits & Orchards — {scope_label(sel)}", sel, "Orchard area, fruit trees by kind, bearing age and where each fruit is grown")

@st.cache_data
def fruit_table():
    x = facts[facts.tid == "6.4"]
    p = x.pivot_table(index=["admin", "category"], columns="measure", values="value", aggfunc="first", observed=True).reset_index()
    p = p.rename(columns={"NUMBER OF FARMS REPORTING FRUIT TREES": "farms", "NUMBER OF FRUIT TREES | BEARING AGE": "bearing", "NUMBER OF FRUIT TREES | NON-BEARING AGE": "nonbearing",
                          "NUMBER OF FRUIT TREES | TOTAL": "trees", "NUMBER OF FRUIT TREES | IN COMPACT PLANTATION": "compact", "NUMBER OF FRUIT TREES | SCATTERED": "scattered",
                          "NUMBER OF FRUIT TREES | AREA OF GRAPES": "grapes_area", "NUMBER OF FRUIT TREES | AREA OF BANANA": "banana_area"})
    p["fruit"] = p.category.astype(str).str.title().str.replace("(2Nd Listing)", "(2nd listing)", regex=False).str.replace("Kino/Fruiter", "Kinnow / Fruiter").str.replace("Persimmon/Japani Imlok", "Persimmon (Japani phal)")
    return p
@st.cache_data
def orchards():
    x = facts[(facts.tid == "6.3")]
    return x.pivot_table(index=["admin", "category"], columns="measure", values="value", aggfunc="first", observed=True).reset_index()
F = fruit_table(); O = orchards()
me = F[F.admin == sel["area"]]
trees = me[me.trees.notna() & ~me.fruit.isin(["Grapes", "Banana"])]
oc = O[(O.admin == sel["area"]) & (O.category == "TOTAL")]
o_area = oc["FARMS REPORTING ORCHARDS | AREA UNDER ORCHARD"].iloc[0] if len(oc) else r.orchard_area
o_farms = oc["FARMS REPORTING ORCHARDS | NUMBER"].iloc[0] if len(oc) else np.nan
tt = trees.trees.sum(); bear = trees.bearing.sum()
top = trees.sort_values("trees", ascending=False)
g_area = me.loc[me.fruit == "Grapes", "grapes_area"].sum(); b_area = me.loc[me.fruit == "Banana", "banana_area"].sum()
kpi_cards([("Orchard area", fmt(o_area), "acres", "🌳"), ("Farms with orchards", fmt(o_farms), f"{pct(o_farms / r.farms * 100)} of all farms" if pd.notna(o_farms) else "", "🏡"),
           ("Fruit trees", fmt(tt), f"{pct(bear / tt * 100, 0)} of bearing age" if tt else "", "🍎"),
           ("Leading fruit", top.fruit.iloc[0] if len(top) else "–", f"{fmt(top.trees.iloc[0])} trees ({pct(top.trees.iloc[0] / tt * 100, 0)})" if len(top) else "", "🥭"),
           ("Grapes", fmt(g_area), "acres", "🍇"), ("Banana", fmt(b_area), "acres", "🍌"),
           ("Kinds of fruit", f"{(trees.trees > 0).sum()}", "with at least one tree", "🧺"),
           ("Young trees", pct((tt - bear) / tt * 100, 0) if tt else "–", "not yet bearing fruit — future supply", "🌱")])
section("Which fruits", "number of trees by kind and age")
d = top[top.trees > 0].head(15).sort_values("trees").copy()
fig = go.Figure()
for i, (c, n) in enumerate([("bearing", "Bearing age"), ("nonbearing", "Not yet bearing")]):
    fig.add_bar(y=d.fruit, x=d[c], name=n, orientation="h", marker_color=["#c2410c", "#f6c445"][i], marker_line_color="white", marker_line_width=2,
                hovertemplate="%{y} — " + n + ": %{x:,.0f}<extra></extra>")
fig.add_scatter(x=d.trees, y=d.fruit, mode="text", text=[fmt(v) for v in d.trees], textposition="middle right", textfont=dict(size=11.5, color=TEXT), showlegend=False, hoverinfo="skip")
fig.update_layout(barmode="stack", title="Fruit trees — top 15 (bearing vs not yet bearing)"); fig.update_xaxes(range=[0, d.trees.max() * 1.18], showticklabels=False)
c1, c2 = st.columns([3, 2])
with c1: show(style(fig, max(380, 30 * len(d) + 140)))
with c2:
    dd = top[top.trees > 0].copy(); dd["young_pct"] = dd.nonbearing / dd.trees * 100
    dd = dd[dd.trees >= max(dd.trees.max() * 0.02, 1)]
    show(hbar(dd, "young_pct", "fruit", "Share of young (not yet bearing) trees", "% of trees", text_fmt=lambda v: f"{v:.0f}%", color="#e9822b", top=15))
    st.caption("A high share of young trees signals new planting — supply of that fruit will rise as trees mature.")
section("Where is each fruit grown", "choose a fruit")
fruits = top[top.trees > 0].fruit.tolist() or F[F.admin == "Pakistan"].sort_values("trees", ascending=False).fruit.tolist()
with sticky_bar("fr"):
    fr = st.selectbox("Fruit", fruits, index=0, key="fr_pick")
dist = district_frame(sel, kpi)[["admin", "province", "division"]]
fd = F[(F.fruit == fr) & F.admin.isin(dist.admin)][["admin", "trees", "bearing", "nonbearing", "farms"]]
fd = dist.merge(fd, on="admin", how="left")
c1, c2 = st.columns([3, 2])
with c1:
    if fd.trees.fillna(0).sum() > 0: map_or_note(fd, "trees", f"{fr} trees by district", f"{fr} trees", sel)
    else: note(f"No {fr.lower()} trees recorded in the districts of {scope_label(sel)}.")
with c2:
    if fd.trees.fillna(0).sum() > 0: show(hbar(fd[fd.trees > 0], "trees", "admin", f"Top districts — {fr} trees", "Trees", top=15, color="#c2410c"))
if sel["level"] == "Pakistan":
    section("Fruit by province", "share of each fruit's trees")
    pv = F[F.admin.isin(["Punjab", "Sindh", "Khyber Pakhtunkhwa", "Balochistan", "Islamabad"])].pivot_table(index="fruit", columns="admin", values="trees", aggfunc="sum").fillna(0)
    pv = pv.loc[top[(top.trees > 0) & (top.fruit != "Others")].head(12).fruit].reset_index()
    show(stacked(pv, "fruit", [c for c in ["Punjab", "Sindh", "Khyber Pakhtunkhwa", "Balochistan", "Islamabad"] if c in pv], ["Punjab", "Sindh", "KP", "Balochistan", "Islamabad"][:sum(c in pv for c in ["Punjab", "Sindh", "Khyber Pakhtunkhwa", "Balochistan", "Islamabad"])],
                 "Where the top 12 fruits are grown (% of trees)"))
section("Other trees on farms", "timber, fuel-wood and shade trees (Table 6.18)")
x618 = get(facts, "6.18", area=sel["area"], category="TOTAL").drop_duplicates("measure", keep="first").set_index("measure").value
TR = [("Shisham", "NUMBER OF TREES | SHISHAM"), ("Kikar", "NUMBER OF TREES | KIKAR"), ("Neem / Dherik / Bakain", "NUMBER OF TREES | NEEM/ DHERIK/ BEKAIN"),
      ("Sareen (Siris)", "NUMBER OF TREES | SAREEN (SARAS)"), ("Simbal", "NUMBER OF TREES | SIMBAL"), ("Poplar / Eucalyptus", "NUMBER OF TREES | POPULAR/ EUCALYPTUS"),
      ("Chir / Partal / Deodar / Kail", "NUMBER OF TREES | CHEER/ PARTAL/ DEODAR/ KAIL"), ("Other non-fruit trees", "NUMBER OF TREES | OTHER NON-FRUIT TREES")]
nt = pd.DataFrame({"tree": [a for a, _ in TR], "n": [x618.get(m) for _, m in TR]}).dropna()
kpi_cards([("Non-fruit trees", fmt(nt.n.sum()), "on farms", "🌲"), ("Farms with such trees", fmt(x618.get("NUMBER OF TREES | NUMBER OF FARMS REPORTING NON-FRUIT TREES")), "", "🏡"),
           ("Per reporting farm", f"{x618.get('NUMBER OF TREES | AVERAGE NON-FRUIT TREES PER REPORTED FARM', float('nan')):.0f}", "trees on average", "🌳"),
           ("Per acre", f"{x618.get('AVERAGE NUMBER OF TREES PER ACRE OF FARMS REPORTING NON-FRUIT TREES', float('nan')):.1f}", "trees per acre of those farms", "📏")])
show(hbar(nt[nt.n > 0], "n", "tree", "Non-fruit trees on farms", "Trees", color="#008a17"))
section("Orchards by farm size", "farms reporting orchards and orchard area")
SIZE = ["UNDER 1.0", "1.0 TO UNDER 2.5", "2.5 TO UNDER 5.0", "5.0 TO UNDER 7.5", "7.5 TO UNDER 12.5", "12.5 TO UNDER 25.0", "25.0 TO UNDER 50.0", "50.0 TO UNDER 100.0", "100.0 AND ABOVE"]
os_ = O[(O.admin == sel["area"]) & O.category.isin(SIZE)].set_index("category").reindex(SIZE)
if len(os_.dropna(how="all")):
    lbl = [o.replace(" TO UNDER ", "–").replace(".0", "").replace(" AND ABOVE", "+").replace("UNDER ", "<") + " ac" for o in os_.index]
    c1, c2 = st.columns(2)
    with c1: show(vbar(lbl, os_["FARMS REPORTING ORCHARDS | NUMBER"], "Farms with orchards, by farm size", "Farms", colors="#1b7f5b"))
    with c2: show(vbar(lbl, os_["FARMS REPORTING ORCHARDS | AREA UNDER ORCHARD"], "Orchard area by farm size (acres)", "Acres", colors="#c2410c"))
table_toggle(top[["fruit", "trees", "bearing", "nonbearing", "compact", "scattered", "farms"]].rename(columns={"fruit": "Fruit", "trees": "Trees", "bearing": "Bearing age",
             "nonbearing": "Not yet bearing", "compact": "In compact plantation", "scattered": "Scattered", "farms": "Farms reporting"}).round(0), "t_fruits")
st.caption("Source: PBS Tables 6.3 and 6.4. Grapes and banana are recorded as area (acres), not tree counts. PBS lists 'Plum' twice in Table 6.4; the second listing is kept separately.")
