import streamlit as st, pandas as pd, numpy as np
from lib import *
facts, kpi, adm, geo = load(); sel = st.session_state["sel"]
T = load_trends(); S = load_series()
area = sel["province"] if sel["province"] in ("Punjab", "Sindh", "Khyber Pakhtunkhwa", "Balochistan") else "Pakistan"
page_header(f"Trends — {short(area)}", sel, "How agriculture changed since the previous censuses: land & crops 2010 → 2024, livestock 2006 → 2024, machinery 2004 → 2024")
if sel["level"] in ("Division", "District"):
    note(f"PBS publishes census-to-census comparisons only for Pakistan and the provinces, so this page shows <b>{area}</b>.")
if sel["province"] == "Islamabad":
    note("Islamabad was part of Punjab in the earlier censuses and has no separate comparison, so this page shows <b>Pakistan</b>.")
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
    part = st.segmented_control("Show", ["🌾 Land & crops (2010 → 2024)", "🐄 Livestock (2006 → 2024)", "🚜 Machinery (2004 → 2024)", "🗺️ Provinces compared"],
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
section("All comparison figures", f"{short(area)} · as published in the PBS 2024 census reports")
tb = t.reset_index()[["section", "group", "item", "base_year", "base", "y2024", "pct", "note"]].rename(columns={
    "section": "Section", "group": "Group", "item": "Item", "base_year": "Previous census", "base": "Previous value", "y2024": "2024 value", "pct": "Change (%)", "note": "Note"})
with st.container(border=True):
    st.dataframe(tb.round({"Change (%)": 1}), width="stretch", hide_index=True, height=420)
st.download_button("⬇️ Download comparison data (CSV)", tb.to_csv(index=False).encode(), f"trends_{short(area)}.csv", "text/csv")
