import streamlit as st, pandas as pd, numpy as np
from lib import *
facts, kpi, adm, geo = load(); sel = st.session_state["sel"]
T = load_trends(); S = load_series()
area = sel["province"] if sel["province"] in ("Punjab", "Sindh", "Khyber Pakhtunkhwa", "Balochistan") else "Pakistan"
page_header(f"Trends — {short(area) if sel['level'] in ('Pakistan', 'Province') and sel['province'] != 'Islamabad' else short(sel['area'])}", sel,
            "How agriculture changed since the previous censuses: land & crops 2010 → 2024, livestock 2006 → 2024, machinery 2004 → 2024")
if sel["level"] in ("Division", "District") or sel["province"] == "Islamabad":
    dsel, dnotes, _ = current_trends()
    nm = short(sel["area"])
    section(f"{nm}: previous census vs 2024", "compiled from the earlier census district reports")
    if dsel is None:
        note(f"No earlier-census figures can be matched to <b>{nm}</b> as a whole" + (": " + dnotes[0] if dnotes else "") + ".")
    else:
        c1, c2 = st.columns(2)
        with c1: then_now(["Farms", "Land use", "Crops", "Tenure"], "Land & crops", items=["Number of farms", "Cultivated area (acres)", "Cropped area (acres)", "Wheat area (acres)", "Rice area (acres)", "Cotton area (acres)", "Sugarcane area (acres)", "Maize area (acres)", "Fodder area (acres)", "Orchard area (acres)"])
        with c2:
            then_now(["Cattle", "Buffaloes", "Sheep", "Goats", "Draught animals"], "Livestock", items=["Total cattle", "Total buffaloes", "Total goats", "Total sheep", "Camels", "Asses"])
            then_now(["Tractors", "Tubewells & lift pumps"], "Machinery", items=["Total tractors", "Tubewells", "Lift pumps"])
    section(f"{short(area)}: PBS summary comparison", "the rest of this page shows the province / national picture from the PBS 2024 reports")
t = T[T.area == area].set_index("item")
def ch(item):
    r = t.loc[item]; return r.base, r.y2024, r.pct
def card(label, item, icon, yrs):
    b, n, p = ch(item)
    return (label, f"{'+' if p >= 0 else ''}{p:.0f}%", f"{fmt(b)} ({yrs}) → {fmt(n)} (2024)", icon)
kpi_cards([card("Farms", "Number of farms", "🏡", 2010), card("Cultivated area", "Cultivated area (acres)", "🌱", 2010),
           card("Wheat area", "Wheat area (acres)", "🌾", 2010), card("Cotton area", "Cotton area (acres)", "☁️", 2010),
           card("Cattle", "Total cattle", "🐄", 2006), card("Goats", "Total goats", "🐐", 2006),
           card("Tractors", "Total tractors", "🚜", 2004), card("Tubewells & lift pumps", "Tubewells + lift pumps", "🛢️", 2004)])
note("Earlier censuses were sample-based (agriculture 2010, livestock 2006; machinery 2004 partly), while 2024 is a complete digital count — part of the change can come from the change in method.")

def diverging(df, title, h=None):
    d = df.sort_values("pct")
    col = np.where(d.pct >= 0, "#1b7f5b", "#d94841")
    fig = go.Figure(go.Bar(x=d.pct, y=d.label, orientation="h", marker=dict(color=col, cornerradius=4),
                           text=[f"{'+' if v >= 0 else ''}{v:.0f}%" for v in d.pct], textposition="outside", cliponaxis=False, textfont=dict(color=TEXT, size=12),
                           customdata=np.stack([d.base.map(fmt), d.y2024.map(fmt)], axis=-1),
                           hovertemplate="<b>%{y}</b><br>%{customdata[0]} → %{customdata[1]}<br>Change: %{text}<extra></extra>"))
    lo, hi = min(d.pct.min(), 0), max(d.pct.max(), 0); pad = (hi - lo) * 0.18 + 5
    fig.update_layout(title=title); fig.update_xaxes(range=[lo - pad, hi + pad], ticksuffix="%", zeroline=True, zerolinecolor="#9aa8a1", zerolinewidth=1.5)
    return style(fig, h or max(300, 30 * len(d) + 100), legend=False)

def oldnew(df, y0, title, h=None):
    d = df.copy()
    fig = go.Figure()
    for i, (c, n) in enumerate([("base", str(y0)), ("y2024", "2024")]):
        fig.add_bar(y=d.label, x=d[c], name=n, orientation="h", marker=dict(color=["#9dc8f7", "#1b7f5b"][i], cornerradius=3),
                    text=[fmt(v) for v in d[c]], textposition="outside", textfont=dict(size=11, color=TEXT), cliponaxis=False,
                    hovertemplate="%{y} — " + n + ": %{text}<extra></extra>")
    mx = np.nanmax(d[["base", "y2024"]].values)
    fig.update_layout(barmode="group", title=title, bargap=0.25, bargroupgap=0.06)
    fig.update_xaxes(range=[0, mx * 1.22], showticklabels=False, showgrid=False); fig.update_yaxes(autorange="reversed")
    return style(fig, h or max(320, 52 * len(d) + 110))

def sub(items, labels=None):
    d = t.loc[[i for i in items if i in t.index]].reset_index()
    d["label"] = labels or [i.replace(" (acres)", "") for i in d["item"]]
    return d

with sticky_bar("tr"):
    part = st.segmented_control("Show", ["🌾 Land & crops (2010 → 2024)", "🐄 Livestock (2006 → 2024)", "🚜 Machinery (2004 → 2024)", "🗺️ Provinces compared", "🏘️ Districts compared"],
                                default="🌾 Land & crops (2010 → 2024)", key="tr_part") or "🌾 Land & crops (2010 → 2024)"

if part.startswith("🌾"):
    section("Land and farms", "2010 → 2024")
    c1, c2 = st.columns(2)
    with c1:
        d = sub(["Number of farms", "Farm area (acres)", "Average farm size (acres)", "Fragmented farms", "Cultivated area (acres)", "Uncultivated area (acres)",
                 "Cropped area (acres)", "Kharif crops area (acres)", "Rabi crops area (acres)", "Owner farms", "Tenant farms", "Owner-cum-tenant farms"])
        show(diverging(d, "Change since 2010 (%)"))
    with c2:
        d = sub(["Cultivated area (acres)", "Uncultivated area (acres)", "Cropped area (acres)", "Kharif crops area (acres)", "Rabi crops area (acres)"])
        show(oldnew(d, 2010, "Land use (acres): 2010 vs 2024"))
    section("Crops", "area in acres, 2010 → 2024")
    c1, c2 = st.columns([3, 2])
    crops = ["Wheat area (acres)", "Rice area (acres)", "Cotton area (acres)", "Maize area (acres)", "Sugarcane area (acres)", "Fodder area (acres)", "Orchard area (acres)"]
    with c1: show(oldnew(sub(crops), 2010, "Crop area: 2010 vs 2024 (acres)"))
    with c2: show(diverging(sub(crops), "Change in crop area since 2010 (%)"))
    nn = t[t.note != ""]
    if len(nn): note("⚠️ " + nn.note.iloc[0].replace("Punjab value derived", "the Punjab 2010 value for cotton, sugarcane, maize and fodder is derived") + ".")
    b, n, p = ch("Cropping intensity (%)"); b2, n2, p2 = ch("Land use intensity (%)")
    insight(f"Cropping intensity moved from <b>{b:.0f}%</b> to <b>{n:.0f}%</b>, and land-use intensity from <b>{b2:.0f}%</b> to <b>{n2:.0f}%</b> between 2010 and 2024.")
elif part.startswith("🐄"):
    section("Herd size", "2006 → 2024")
    c1, c2 = st.columns([3, 2])
    tot = ["Total cattle", "Total buffaloes", "Total goats", "Total sheep", "Asses", "Camels", "Horses", "Mules"]
    d = sub(tot, ["Cattle", "Buffaloes", "Goats", "Sheep", "Asses", "Camels", "Horses", "Mules"])
    with c1: show(oldnew(d, 2006, "Number of animals: 2006 vs 2024"))
    with c2: show(diverging(d, "Change since 2006 (%)"))
    section("Inside the herd", "milk animals and youngstock")
    d = sub(["Cows (3 yrs+)", "In-milk cows", "Bullocks (3 yrs+)", "Cattle youngstock (<3 yrs)", "Female buffaloes (3 yrs+)", "In-milk buffaloes", "Male buffaloes (3 yrs+)",
             "Buffalo youngstock (<3 yrs)", "Female goats (1 yr+)", "Male goats (1 yr+)", "Female sheep (1 yr+)", "Male sheep (1 yr+)"])
    show(diverging(d, "Change since 2006 by type of animal (%)"))
else:
    pass
if part.startswith("🚜"):
    section("Tractors", "2004 → 2024")
    c1, c2 = st.columns(2)
    makes = ["Massey Ferguson", "Fiat", "Belarus", "New Holland", "Ford", "IMT", "Other makes"]
    with c1: show(oldnew(sub(makes), 2004, "Tractors by make: 2004 vs 2024"))
    with c2: show(oldnew(sub(["Cultivators", "Rotavators", "Chisel ploughs", "Disk ploughs", "Mould board ploughs", "Ridgers", "Disk harrows"]), 2004, "Implements owned: 2004 vs 2024"))
    section("Tubewells and pumps", "2004 → 2024")
    c1, c2 = st.columns(2)
    with c1: show(oldnew(sub(["Electric", "Diesel", "Solar", "Petrol", "Other power"]), 2004, "Tubewells & lift pumps by power source"))
    with c2: show(oldnew(sub(["Centrifugal", "Turbine", "Submersible pump", "Well with pump", "Lift pumps"]), 2004, "Tubewells by type, and lift pumps"))
    b, n, p = ch("Diesel"); s_ = t.loc["Solar"].y2024
    insight(f"Diesel pumps fell from <b>{fmt(b)}</b> to <b>{fmt(n)}</b> ({p:.0f}%), while <b>{fmt(s_)}</b> solar pumps — none recorded in 2004 — now power irrigation.")
    section("Thirty-year view", "Agricultural Machinery Census 1994 & 2004 and Agricultural Census 2024")
    c1, c2 = st.columns(2)
    for c, it in [(c1, "Tractors"), (c2, "Tubewells & lift pumps")]:
        x = S[(S["item"] == it) & (S.area != "Islamabad")]
        fig = go.Figure()
        for i, a in enumerate(["Pakistan", "Punjab", "Sindh", "Khyber Pakhtunkhwa", "Balochistan"]):
            y = x[x.area == a]
            hl = a == area
            fig.add_scatter(x=y.year, y=y.value, mode="lines+markers+text" if (hl or a == "Pakistan") else "lines+markers", name=short(a),
                            line=dict(color=SERIES[i], width=3.5 if hl else 2), marker=dict(size=9 if hl else 7),
                            text=[fmt(v) for v in y.value], textposition="top center", textfont=dict(size=11, color=TEXT),
                            hovertemplate=a + " %{x}: %{y:,.0f}<extra></extra>")
        fig.update_layout(title=f"{it}, 1994 – 2004 – 2024"); fig.update_xaxes(tickvals=[1994, 2004, 2024], range=[1991, 2027]); fig.update_yaxes(rangemode="tozero")
        with c: show(style(fig, 440))
    st.caption("Islamabad was counted within Punjab in 1994 and 2004.")
if part.startswith("🗺️"):
    section("Change by province", "% change between the previous census and 2024")
    items = ["Number of farms", "Average farm size (acres)", "Cultivated area (acres)", "Cropped area (acres)", "Wheat area (acres)", "Rice area (acres)", "Cotton area (acres)",
             "Sugarcane area (acres)", "Maize area (acres)", "Orchard area (acres)", "Total cattle", "Total buffaloes", "Total goats", "Total sheep", "Total tractors", "Tubewells + lift pumps"]
    areas = ["Pakistan", "Punjab", "Sindh", "Khyber Pakhtunkhwa", "Balochistan"]
    M = T[T["item"].isin(items)].pivot_table(index="item", columns="area", values="pct", aggfunc="first").reindex(index=items, columns=areas)
    lab = [i.replace(" (acres)", "") + (" (2010)" if i in T[T.base_year == 2010]["item"].values else " (2006)" if i in T[T.base_year == 2006]["item"].values else " (2004)") for i in M.index]
    z = M.clip(-100, 100).values
    fig = go.Figure(go.Heatmap(z=z, x=[short(a) for a in areas], y=lab, colorscale=[[0, "#c0392b"], [0.5, "#f4f4f2"], [1, "#1b7f5b"]], zmid=0, zmin=-100, zmax=100,
                               text=[[("" if pd.isna(v) else f"{'+' if v >= 0 else ''}{v:.0f}%") for v in r] for r in M.values], texttemplate="%{text}",
                               textfont=dict(size=12), hovertemplate="%{y} — %{x}: %{text}<extra></extra>", colorbar=dict(title=None, ticksuffix="%", thickness=12)))
    fig.update_layout(title="Census-to-census change (%) — base year in brackets"); fig.update_yaxes(autorange="reversed"); fig.update_xaxes(side="top")
    fig = style(fig, 680, legend=False); fig.update_layout(margin=dict(t=110), title=dict(y=0.98, yanchor="top"))
    show(fig)
    st.caption("Colours are capped at ±100%; labels show the actual change. ⚠️ Punjab's 2010 cotton, sugarcane and maize values are derived (PBS Punjab report repeats the national figure).")
if part.startswith("🏘️"):
    DT = load_dtrends().copy()
    scope = sel["province"] if sel["province"] else None
    if scope: DT = DT[DT.province == scope]
    if sel.get("division"):
        mem = set(adm[(adm.level == "District") & (adm.division == sel["division"])].admin)
        DT = DT[DT.districts_2024.map(lambda s: bool(set(s.split("; ")) & mem))]
    where = short(sel["division"]) if sel.get("division") else ("All Pakistan" if not scope else short(scope))
    section("Change by district", f"{where} · earlier census district reports vs 2024")
    IT = {"Number of farms": "Number of farms (2010)", "Cultivated area (acres)": "Cultivated area (2010)", "Cropped area (acres)": "Cropped area (2010)",
          "Wheat area (acres)": "Wheat area (2010)", "Rice area (acres)": "Rice area (2010)", "Cotton area (acres)": "Cotton area (2010)",
          "Sugarcane area (acres)": "Sugarcane area (2010)", "Maize area (acres)": "Maize area (2010)", "Fodder area (acres)": "Fodder area (2010)",
          "Orchard area (acres)": "Orchard area (2010)", "Total cattle": "Cattle (2006)", "Total buffaloes": "Buffaloes (2006)", "Total goats": "Goats (2006)",
          "Total sheep": "Sheep (2006)", "Camels": "Camels (2006)", "Total tractors": "Tractors (2004)", "Tubewells": "Tubewells (2004)"}
    avail = [i for i in IT if i in set(DT["item"])]
    with sticky_bar("trd"):
        pick = st.selectbox("Indicator", avail, format_func=lambda i: IT[i], key="trd_item")
    x = DT[(DT["item"] == pick) & (DT.base >= MIN_BASE)].copy()
    x["flag"] = ~x.pct.between(*BIG_CHANGE)
    # one row per 2024 district for the map (split districts share their old district's change)
    rows = [(d_, r.pct, r.old_units, r.districts_2024, r.base, r.y2024, r.flag) for r in x.itertuples() for d_ in r.districts_2024.split("; ")]
    m = pd.DataFrame(rows, columns=["admin", "pct", "old", "group", "base", "y2024", "flag"])
    m = m[m.admin != "Islamabad"]
    m["key"] = m.admin.map(lambda a: MAP_KEY.get(a, a)); m = m.drop_duplicates("key")
    feats = [f for f in geo["features"] if f["id"] in set(m.key)]
    m["txt"] = [f"{p:+.0f}%" + (" ⚠" if fl else "") for p, fl in zip(m.pct, m.flag)]
    m["hov"] = [f"{fmt(b)} → {fmt(y)}" + (f"<br>compared on old boundary: {o.title()}" if ";" in g else "") for b, y, o, g in zip(m.base, m.y2024, m.old, m.group)]
    lons = [c[0] for f in feats for poly in f["geometry"]["coordinates"] for c in poly[0]]; lats = [c[1] for f in feats for poly in f["geometry"]["coordinates"] for c in poly[0]]
    span = max(max(lons) - min(lons), (max(lats) - min(lats)) * 1.3) if lons else 18
    fig = px.choropleth_map(m, geojson={"type": "FeatureCollection", "features": feats}, locations="key", featureidkey="id", color=m.pct.clip(-100, 100),
                            color_continuous_scale=[[0, "#b3261e"], [0.5, "#f4f4f2"], [1, "#13734d"]], range_color=[-100, 100], map_style="white-bg",
                            custom_data=["admin", "txt", "hov"], center=dict(lon=(max(lons) + min(lons)) / 2 if lons else 69, lat=(max(lats) + min(lats)) / 2 if lats else 30),
                            zoom=max(3.2, min(9, 8.6 - np.log2(max(span, 0.05)) - 0.35)), opacity=0.95)
    fig.update_traces(marker_line_color="#ffffff", marker_line_width=0.8, hovertemplate="<b>%{customdata[0]}</b><br>Change: %{customdata[1]}<br>%{customdata[2]}<extra></extra>")
    fig.update_layout(title=f"{IT[pick]} → 2024: change (%)", coloraxis_colorbar=dict(title=None, ticksuffix="%", thickness=12, len=0.75))
    c1, c2 = st.columns([3, 2])
    with c1: show(style(fig, 560, legend=False))
    with c2:
        r = x.sort_values("pct").dropna(subset=["pct"])
        r["label"] = [(", ".join(short(a) for a in g.split("; ")) if len(g) < 60 else o.title() + " (old district)") + (" ⚠" if f else "") for g, o, f in zip(r.districts_2024, r.old_units, r.flag)]
        top = pd.concat([r.head(8), r.tail(8)]).drop_duplicates("group")
        col = np.where(top.pct >= 0, "#1b7f5b", "#d94841")
        f2 = go.Figure(go.Bar(x=top.pct.clip(-100, 400), y=top.label, orientation="h", marker=dict(color=col, cornerradius=4),
                              text=[f"{p:+.0f}%" for p in top.pct], textposition="outside", cliponaxis=False, textfont=dict(size=11, color=TEXT),
                              hovertemplate="%{y}: %{text}<extra></extra>"))
        lo, hi = min(top.pct.clip(-100, 400).min(), 0), max(top.pct.clip(-100, 400).max(), 0); pad = (hi - lo) * 0.25 + 5
        f2.update_layout(title="Largest falls and rises"); f2.update_yaxes(autorange="reversed")
        f2.update_xaxes(range=[lo - pad, hi + pad], ticksuffix="%", zeroline=True, zerolinecolor="#9aa8a1")
        show(style(f2, 560, legend=False))
    if sel["level"] == "District":
        me = x[x.districts_2024.str.split("; ").map(lambda s: sel["district"] in s)]
        if len(me):
            r_ = me.iloc[0]
            insight(f"<b>{short(sel['district'])}</b>: {IT[pick]} {fmt(r_.base)} → {fmt(r_.y2024)} in 2024 (<b>{r_.pct:+.0f}%</b>)" +
                    (f", measured on the old {r_.old_units.title()} boundary" if r_.n_districts > 1 else "") + (" ⚠" if r_.flag else "") + ".")
        else:
            note(f"No earlier figure for {short(sel['district'])} on this indicator.")
    note("Districts created after the earlier census are compared on the old boundary: e.g. Sujawal + Thatta against old Thatta, the seven Karachi districts against old Karachi. "
         "They share one colour on the map. Areas with fewer than 100 (acres / animals / machines) in the earlier census are left out. ⚠ marks changes above +300% or below −75%, which can come from differences in census coverage or method (earlier censuses were sample-based) — check before quoting.")
    if pick in IT and IT[pick].endswith("(2010)") and (not scope or scope == "Balochistan"):
        note("Balochistan has no 2010 comparison: the Agricultural Census 2010 district tables for Balochistan are not available on the PBS website. Kurram, Orakzai and North/South Waziristan were not covered in 2010.")
    tb2 = x.assign(**{"2024 districts": x.districts_2024, "Earlier district(s)": x.old_units.str.title()})[["province", "Earlier district(s)", "2024 districts", "base_year", "base", "y2024", "pct", "flag"]]
    tb2["flag"] = np.where(tb2.flag, "⚠ large change", "")
    tb2 = tb2.rename(columns={"province": "Province", "base_year": "Earlier census", "base": "Earlier value", "y2024": "2024 value", "pct": "Change (%)", "flag": "Check"}).sort_values(["Province", "2024 districts"])
    with st.container(border=True):
        st.dataframe(tb2.round({"Change (%)": 1, "Earlier value": 0, "2024 value": 0}), width="stretch", hide_index=True, height=380)
    st.download_button("⬇️ Download district comparison (CSV)", tb2.to_csv(index=False).encode(), f"district_trends_{pick[:20]}.csv", "text/csv")
    st.caption("Sources: PBS Agricultural Census 2010 (Punjab, Sindh, KP district tables), Livestock Census 2006 and Agricultural Machinery Census 2004 provincial reports; 2024 from the dashboard data. "
               "Earlier district totals were checked to add up exactly to the provincial totals in the same reports and to PBS's 2024 summary tables.")
section("All comparison figures", f"{short(area)} · as published in the PBS 2024 census reports")
tb = t.reset_index()[["section", "group", "item", "base_year", "base", "y2024", "pct", "note"]].rename(columns={
    "section": "Section", "group": "Group", "item": "Item", "base_year": "Previous census", "base": "Previous value", "y2024": "2024 value", "pct": "Change (%)", "note": "Note"})
with st.container(border=True):
    st.dataframe(tb.round({"Change (%)": 1}), width="stretch", hide_index=True, height=420)
st.download_button("⬇️ Download comparison data (CSV)", tb.to_csv(index=False).encode(), f"trends_{short(area)}.csv", "text/csv")
