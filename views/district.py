import streamlit as st, pandas as pd
from lib import *
facts, kpi, adm, geo = load(); sel = st.session_state["sel"]
dist = kpi[kpi.level == "District"].copy()
opts = dist.sort_values(["province", "admin"]).admin.tolist()
pref = dist[dist.province == sel["province"]].sort_values("admin").admin.tolist() if sel["province"] else []
default = sel["district"] if sel["district"] in opts else (pref[0] if pref else opts[0])
page_header("District Profile", sel, "Report card for any district, ranked within its province")
with sticky_bar("dist"):
    d = st.selectbox("Choose a district", opts, index=opts.index(default), format_func=lambda a: f"{short(a)} ({dist.set_index('admin').province[a]})")
r = row(kpi, d); prov = r.province; pr = row(kpi, prov)
section(f"{short(d)}", f"{short(r.division)} Division · {prov}")
peers = dist[dist.province == prov]
TID = {"farms": "1.1", "farm_area": "1.1", "cultivated_area": "1.1", "cropped_area": "6.1", "avg_farm_size": "1.1", "cropping_intensity": "6.1", "irrigated_pct": "4.2",
       "female_farm_pct": "1.9", "wheat_area": "6.9", "rice_area": "6.10", "cotton_area": "6.11", "sugarcane_area": "6.13", "maize_area": "6.12", "fodder_area": "6.16",
       "cattle": "7.1", "buffaloes": "7.1", "goats": "7.1", "sheep": "7.1", "camels": "7.1", "tractors": "8.1", "tubewells": "8.11", "solar_tw_pct": "8.11", "tunnel_farms": "6.19"}
FL = flags()
IND = [("Number of farms", "farms"), ("Farm area (acres)", "farm_area"), ("Cultivated area (acres)", "cultivated_area"), ("Cropped area (acres)", "cropped_area"),
       ("Average farm size (acres)", "avg_farm_size"), ("Cropping intensity (%)", "cropping_intensity"), ("Irrigated share (%)", "irrigated_pct"),
       ("Female-operated farms (%)", "female_farm_pct"), ("Wheat area (acres)", "wheat_area"), ("Rice area (acres)", "rice_area"), ("Cotton area (acres)", "cotton_area"),
       ("Sugarcane area (acres)", "sugarcane_area"), ("Maize area (acres)", "maize_area"), ("Fodder area (acres)", "fodder_area"), ("Cattle", "cattle"),
       ("Buffaloes", "buffaloes"), ("Goats", "goats"), ("Sheep", "sheep"), ("Camels", "camels"), ("Tractors", "tractors"), ("Tubewells", "tubewells"),
       ("Solar tubewells (% of tubewells)", "solar_tw_pct"), ("Tunnel-farming farms", "tunnel_farms")]
TI = {"farms": "Number of farms", "farm_area": "Farm area (acres)", "cultivated_area": "Cultivated area (acres)", "cropped_area": "Cropped area (acres)",
      "avg_farm_size": "Average farm size (acres)", "cropping_intensity": "Cropping intensity (%)", "wheat_area": "Wheat area (acres)", "rice_area": "Rice area (acres)",
      "cotton_area": "Cotton area (acres)", "sugarcane_area": "Sugarcane area (acres)", "maize_area": "Maize area (acres)", "fodder_area": "Fodder area (acres)",
      "cattle": "Total cattle", "buffaloes": "Total buffaloes", "goats": "Total goats", "sheep": "Total sheep", "camels": "Camels", "tractors": "Total tractors", "tubewells": "Tubewells"}
DT_, DN_, _ = trend_table("District", d, prov)
DTi = DT_.set_index("item") if len(DT_) else None
def chg(col):
    if DTi is None or TI.get(col) not in DTi.index: return "–"
    x = DTi.loc[TI[col]]
    if pd.isna(x.pct): return "–"
    return f"{x.pct:+.0f}% (since {int(x.base_year)})" + (" ⚠" if not (BIG_CHANGE[0] <= x.pct <= BIG_CHANGE[1]) else "")
_multi = [n for n in DN_ if "old boundary" in n]
CHG = ("Change vs earlier census (whole old " + _multi[0].split("for the old ", 1)[1].split(" district")[0] + " district)") if _multi else "Change vs earlier census"
rows = []
for lab, col in IND:
    v = r[col]; rank = int(peers[col].rank(ascending=False, method="min")[peers.admin == d].iloc[0]) if pd.notna(v) else None
    share = (v / pr[col] * 100) if col not in RATE_COLS and pd.notna(v) and pr[col] else None
    warn = (d, TID.get(col)) in FL or (d == "Khyber District" and col in ("farms", "farm_area", "avg_farm_size"))
    rows.append({"Indicator": ("⚠️ " if warn else "") + lab, "District": fmt_for(col)(v), f"{prov}": fmt_for(col)(pr[col]),
                 "District share of province": pct(share) if share is not None else "–", f"Rank in {prov} (of {len(peers)})": rank,
                 CHG: chg(col)})
kpi_cards([("Farms", fmt(r.farms), f"{pct(r.farms / pr.farms * 100)} of {prov}", "🏡"), ("Cultivated area", fmt(r.cultivated_area), "acres", "🌱"),
           ("Irrigated share", pct(r.irrigated_pct), f"{prov}: {pct(pr.irrigated_pct)}", "💧"), ("Livestock", fmt(r.livestock_total), "heads, all species", "🐄")])
with st.container(border=True):
    st.dataframe(pd.DataFrame(rows), width="stretch", hide_index=True, height=(len(rows) + 1) * 35 + 4)
for n_ in [n for n in DN_ if "old boundary" in n][:1]: note("ℹ️ Earlier-census figures are for the old " + n_.split("for the old ", 1)[1] + ".")
if DTi is None:
    note("No earlier-census figures could be matched to this district.")
else:
    note("'Change vs earlier census' compares 2024 with the Agricultural Census 2010 (land & crops), Livestock Census 2006 and Agricultural Machinery Census 2004 district tables. "
         "⚠ = change above +300% or below −75%: earlier censuses were sample-based, so such swings may partly reflect method or coverage." +
         (" Land & crop figures have no 2010 comparison here: the 2010 district tables for Balochistan are not on the PBS website." if prov == "Balochistan" else ""))
if any(r_["Indicator"].startswith("⚠️") for r_ in rows):
    note("⚠️ marks figures where PBS's own tables do not add up for this district (or, for Khyber, an implausible farm count). Values are shown as published.")
from report import profile_pdf
c1, c2 = st.columns(2)
c1.download_button("⬇️ Download profile as PDF", profile_pdf(d, r.division, prov, rows), f"{short(d)}_profile.pdf", "application/pdf", type="primary", width="stretch")
c2.download_button("⬇️ Download profile as CSV", pd.DataFrame(rows).to_csv(index=False).encode(), f"{short(d)}_profile.csv", "text/csv", width="stretch")
