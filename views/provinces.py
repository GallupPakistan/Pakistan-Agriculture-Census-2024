import streamlit as st, pandas as pd, numpy as np
from lib import *
facts, kpi, adm, geo = load(); sel = st.session_state["sel"]
page_header("Provinces at a Glance", sel, "Each province side by side — its share of Pakistan's farms, land, crops, livestock and machinery")
PROVS = ["Punjab", "Sindh", "Khyber Pakhtunkhwa", "Balochistan", "Islamabad"]
P = kpi[kpi.admin.isin(PROVS)].set_index("admin").reindex(PROVS); pk = row(kpi, "Pakistan")
SH = [("Farms", "farms"), ("Farm area", "farm_area"), ("Cultivated area", "cultivated_area"), ("Cropped area", "cropped_area"), ("Irrigated area", "irrigated_area"),
      ("Wheat area", "wheat_area"), ("Rice area", "rice_area"), ("Cotton area", "cotton_area"), ("Sugarcane area", "sugarcane_area"), ("Maize area", "maize_area"),
      ("Orchard area", "orchard_area"), ("Cattle", "cattle"), ("Buffaloes", "buffaloes"), ("Goats", "goats"), ("Sheep", "sheep"), ("Camels", "camels"),
      ("Tractors", "tractors"), ("Tubewells", "tubewells"), ("Solar tubewells", "tw_solar")]
SH = SH[::-1]
d = pd.DataFrame({"ind": [s[0] for s in SH]})
for p in PROVS: d[p] = [P.loc[p, c] for _, c in SH]
section("Share of Pakistan's total", "which province holds how much (%)")
names = ["Punjab", "Sindh", "KP", "Balochistan", "Islamabad"]
fig = stacked(d.rename(columns=dict(zip(PROVS, names))), "ind", names, names, "Province shares of national totals (%)", h=760)
show(fig)
insight(f"Punjab holds <b>{P.loc['Punjab','farms']/pk.farms*100:.0f}%</b> of farms but <b>{P.loc['Punjab','tractors']/pk.tractors*100:.0f}%</b> of tractors and "
        f"<b>{P.loc['Punjab','rice_area']/pk.rice_area*100:.0f}%</b> of rice area; Balochistan has <b>{P.loc['Balochistan','farm_area']/pk.farm_area*100:.0f}%</b> of farm area with only "
        f"<b>{P.loc['Balochistan','farms']/pk.farms*100:.0f}%</b> of farms; KP has <b>{P.loc['Khyber Pakhtunkhwa','farms']/pk.farms*100:.0f}%</b> of farms on <b>{P.loc['Khyber Pakhtunkhwa','farm_area']/pk.farm_area*100:.0f}%</b> of the land.")
section("Key indicators by province", "rates and averages")
RATES = [("Average farm size (acres)", "avg_farm_size"), ("Farms under 5 acres (%)", "small_farm_pct"), ("Land inequality (Gini)", "gini"), ("Owner-operated farms (%)", "owner_pct"),
         ("Tenant farms (%)", "tenant_pct"), ("Female-operated farms (%)", "female_farm_pct"), ("Fragmented farms (%)", "fragmented_pct"), ("Uncultivated share of farm area (%)", "uncult_pct"),
         ("Irrigated share of cultivated area (%)", "irrigated_pct"), ("Cropping intensity (%)", "cropping_intensity"), ("Wheat share of cropped area (%)", "share_wheat"),
         ("Rice share of cropped area (%)", "share_rice"), ("Cotton share of cropped area (%)", "share_cotton"), ("Fodder share of cropped area (%)", "share_fodder"),
         ("Livestock per farm", "livestock_per_farm"), ("Cattle + buffaloes per 100 cultivated acres", "large_animals_per_100ac"),
         ("Tractors per 1,000 cultivated acres", "tractors_per_1000_acres"), ("Tractors per 100 farms", "tractors_per_100_farms"), ("Solar tubewells (%)", "solar_tw_pct"),
         ("Tubewells deeper than 150 ft (%)", "deep_tw_pct")]
rows = []
for lab, c in RATES:
    f = fmt_for(c); rr = {"Indicator": lab, "Pakistan": f(pk[c])}
    for p, n in zip(PROVS, names): rr[n] = f(P.loc[p, c])
    rows.append(rr)
with st.container(border=True):
    st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True, height=(len(rows) + 1) * 35 + 4)
section("Land use and cropping intensity by tenure", "do owners use their land more intensively than tenants?")
c1, c2 = st.columns(2)
for c, tid, ttl in [(c1, "5.2", "Land use intensity (%) by tenure"), (c2, "5.3", "Cropping intensity (%) by tenure")]:
    x = facts[(facts.tid == tid) & (facts.category == "TOTAL") & facts.admin.isin(["Pakistan"] + PROVS[:4])]
    pv = x.pivot_table(index="admin", columns="measure", values="value", aggfunc="first", observed=True)
    pv.columns = [m.split(" | ")[-1].replace(" FARMS", "").title() for m in pv.columns]
    pv = pv.reindex(["Pakistan"] + PROVS[:4]).dropna(how="all").reset_index()
    pv["admin"] = pv.admin.map(short)
    fig = go.Figure()
    for i, col in enumerate([k for k in ["Owner", "Owner Cum Tenant", "Tenant"] if k in pv]):
        fig.add_bar(x=pv.admin, y=pv[col], name=col.replace("Owner Cum Tenant", "Owner-cum-tenant"), marker=dict(color=SERIES[i], cornerradius=3),
                    text=[f"{v:.0f}" for v in pv[col]], textposition="outside", textfont=dict(size=11, color=TEXT), cliponaxis=False)
    fig.update_layout(barmode="group", title=ttl); fig.update_yaxes(range=[0, np.nanmax(pv.select_dtypes("number").values) * 1.2], showticklabels=False, showgrid=False)
    with c:
        show(style(fig, 420))
        if len(pv) < 3: st.caption("PBS publishes this table at national level only (provincial reports do not include it).")
x = facts[(facts.tid == "5.4") & (facts.category == "TOTAL") & facts.admin.isin(["Pakistan"] + PROVS[:4])]
pv = x.pivot_table(index="admin", columns="measure", values="value", aggfunc="first", observed=True).reindex(["Pakistan"] + PROVS[:4])
ir, un = pv["AVERAGE INTENSITY OF IRRIGATED FARMS (PERCENT)"], pv["AVERAGE INTENSITY OF UN-IRRIGATED FARMS (PERCENT)"]
dd = pd.DataFrame({"ind": [short(a) for a in pv.index], "A": ir.values, "B": un.values})
show(grouped_hbar(dd, "ind", ["A", "B"], ["Irrigated farms", "Un-irrigated farms"], "Cropping intensity (%) — irrigated vs un-irrigated farms", text_fmt=lambda v: f"{v:.0f}%"))
insight(f"Irrigated farms crop their land <b>{ir['Pakistan'] / 100:.2f}</b> times a year on average against <b>{un['Pakistan'] / 100:.2f}</b> for un-irrigated farms (Pakistan).")
st.download_button("⬇️ Download province table (CSV)", pd.DataFrame(rows).to_csv(index=False).encode(), "provinces_at_a_glance.csv", "text/csv")
section("Change since the previous census", "% change by province — land & crops vs 2010, livestock vs 2006, machinery vs 2004")
T = load_trends()
ITEMS = ["Number of farms", "Farm area (acres)", "Average farm size (acres)", "Cultivated area (acres)", "Cropped area (acres)", "Wheat area (acres)", "Rice area (acres)",
         "Cotton area (acres)", "Sugarcane area (acres)", "Maize area (acres)", "Orchard area (acres)", "Total cattle", "Total buffaloes", "Total goats", "Total sheep",
         "Camels", "Total tractors", "Tubewells"]
tt = T[T["item"].isin(ITEMS)].pivot_table(index="item", columns="area", values="pct", aggfunc="first").reindex(ITEMS)
yrs = T.drop_duplicates("item").set_index("item").base_year.reindex(ITEMS)
tt = tt[["Pakistan", "Punjab", "Sindh", "Khyber Pakhtunkhwa", "Balochistan"]].rename(columns={"Khyber Pakhtunkhwa": "KP"})
isl, _, _ = trend_table("Province", "Islamabad", "Islamabad")
tt["Islamabad"] = isl.set_index("item").pct.reindex(ITEMS).values if len(isl) else np.nan
fig = go.Figure(go.Heatmap(z=tt.values, x=tt.columns, y=[f"{i.replace(' (acres)', '')} (since {int(y)})" for i, y in zip(tt.index, yrs)],
                           zmid=0, zmin=-100, zmax=100, colorscale=[[0, "#e8857c"], [0.5, "#f4f4f2"], [1, "#5fbf8f"]], showscale=False,
                           text=[[("" if pd.isna(v) else f"{v:+.0f}%") for v in r] for r in tt.values], texttemplate="<b>%{text}</b>", textfont=dict(size=12, color="#12241c"),
                           hovertemplate="%{y} — %{x}: %{text}<extra></extra>", xgap=3, ygap=3))
fig.update_layout(title=None); fig.update_yaxes(autorange="reversed"); fig.update_xaxes(side="top", tickfont=dict(size=13, color=TEXT))
fig = style(fig, 40 * len(tt) + 100, legend=False); fig.update_layout(margin=dict(t=40)); show(fig)
note("Earlier censuses were sample-based; 2024 is a complete count. Punjab 2010 values for cotton, sugarcane, maize and fodder are derived (Pakistan minus other provinces) because the PBS Punjab report repeats the national figure. Islamabad's figures come from the earlier census district tables (it was reported inside Punjab then), so PBS's earlier Punjab totals also include it.")
