import streamlit as st, pandas as pd
from lib import *
facts, kpi, adm, geo = load(); sel = st.session_state["sel"]; r = row(kpi, sel["area"])
page_header(f"Farms & Land — {scope_label(sel)}", sel, "Who operates the land, how it is held, and how it is used")
kpi_cards([
    ("Owner-operated", pct(r.owner_farms / r.farms * 100), f"{fmt(r.owner_farms)} farms", "🏠"),
    ("Tenant farms", pct(r.tenant_farms / r.farms * 100), f"{fmt(r.tenant_farms)} farms", "🤝"),
    ("Female-operated", pct(r.female_farm_pct), f"{fmt(r.female_farms)} farms", "👩‍🌾"),
    ("Fragmented farms", pct(r.fragmented_farms / r.farms * 100), f"{fmt(r.fragmented_farms)} farms in 2+ pieces", "🧩"),
], trend=True)
ch = children(sel, kpi) if sel["level"] != "Province" else kpi[(kpi.level == "Division") & (kpi.province == sel["province"])]
if ch.empty: ch = kpi[kpi.level == "Province"]
section("Tenure and gender", "share of farms")
c1, c2 = st.columns(2)
with c1: show(stacked(ch, "admin", ["owner_farms", "oct_farms", "tenant_farms"], ["Owner", "Owner-cum-tenant", "Tenant"], "Tenure of farms"))
with c2: show(stacked(ch, "admin", ["male_farms", "female_farms"], ["Male-operated", "Female-operated"], "Farms by gender of operator"))
section("Land utilization", "how farm area is used")
lu = get(facts, "3.4", area=sel["area"], category="TOTAL").drop_duplicates("measure", keep="first").set_index("measure").value
parts = {"Cultivated": r.cultivated_area,
         "Culturable waste — waterlogged/saline": lu.get("FARM AREA UN-CULTIVATED | CULTURABLE WASTE | WATER LOGGED AND SALINED | AREA"),
         "Culturable waste — other": lu.get("FARM AREA UN-CULTIVATED | CULTURABLE WASTE | OTHER | AREA"),
         "Forest": lu.get("FARM AREA UN-CULTIVATED | FOREST | AREA"), "Un-cultivable": lu.get("FARM AREA UN-CULTIVATED | UN-CULTIVABLE | AREA")}
d = pd.DataFrame({"use": list(parts), "acres": list(parts.values())}).dropna()
c1, c2 = st.columns([2, 3])
with c1: show(hbar(d, "acres", "use", f"Farm area by use (acres)", "Acres"))
with c2:
    dd = district_frame(sel, kpi).assign(uncult_pct=lambda x: x.uncultivated_area / x.farm_area * 100)
    map_or_note(dd, "uncult_pct", "Uncultivated share of farm area by district", "Uncultivated", sel)
section("Who runs the farm and how land is kept", "joint farms, fallow land and completely uncultivated farms")
x18 = get(facts, "1.8", area=sel["area"], category="TOTAL").drop_duplicates("measure", keep="first").set_index("measure").value
x33 = get(facts, "3.3", area=sel["area"], category="TOTAL").drop_duplicates("measure", keep="first").set_index("measure").value
x32 = get(facts, "3.2", area=sel["area"], category="TOTAL").drop_duplicates("measure", keep="first").set_index("measure").value
kpi_cards([("Joint farms", pct(x18.get("JOINT FARMS | % OF TOTAL FARMS")), f"{fmt(x18.get('JOINT FARMS | TOTAL'))} farms run by 2+ households", "👨‍👩‍👧"),
           ("Households on farms", fmt(x18.get("TOTAL FARMS | NUMBER OF ASSOCIATED HHs")), "associated with all farms", "🏘️"),
           ("Current fallow", pct(x33.get("CURRENT FALLOW | % OF CULTIVATED AREA")), f"{fmt(x33.get('CURRENT FALLOW | AREA'))} acres of cultivated land rested", "🟫"),
           ("Completely uncultivated farms", fmt(x32.get("COMPLETELY UNCULTIVATED FARMS | NUMBER")), f"{fmt(x32.get('COMPLETELY UNCULTIVATED FARMS | TOTAL AREA'))} acres", "🏜️")])
jf = pd.DataFrame({"t": ["Individual", "2–3 households", "4–5 households", "6+ households"],
                   "v": [x18.get("INDIVIDUAL FARMS | NUMBER"), x18.get("JOINT FARMS | WITH 2-3 HHs"), x18.get("JOINT FARMS | WITH 4-5 HHs"), x18.get("JOINT FARMS | WITH 6 OR MORE HHs")]})
show(vbar(jf.t, jf.v, "Farms by number of households operating them", "Farms", colors="#7c3aed", h=330))
section("Fragmentation", "farms by number of separate land pieces")
fr = get(facts, "2.1", area=sel["area"], category="TOTAL").drop_duplicates("measure", keep="first").set_index("measure").value
fd = pd.DataFrame({"pieces": ["Not fragmented", "2–3 pieces", "4–5 pieces", "6–9 pieces", "10 or more"],
    "farms": [fr.get("FARMS NOT FRAGMENTED"), fr.get("NUMBER OF FRAGMENTED FARMS | REPORTING 2-3 FRAGMENTED"), fr.get("NUMBER OF FRAGMENTED FARMS | REPORTING 4-5 FREGMENTED"),
              fr.get("NUMBER OF FRAGMENTED FARMS | REPORTING 6-9 FREGMENTED"), fr.get("NUMBER OF FRAGMENTED FARMS | REPORTING 10 OR MORE FREGMENTS")]})
show(vbar(fd.pieces, fd.farms, "Farms by number of land pieces", "Farms"))
table_toggle(ch[["admin", "farms", "owner_farms", "oct_farms", "tenant_farms", "male_farms", "female_farms", "fragmented_farms"]].round(0), "t_farms")

section("Then vs now", "previous agricultural census (2010) compared with 2024")
c1, c2 = st.columns(2)
with c1: then_now(["Farms", "Tenure"], "Farms", items=["Number of farms", "Owner farms", "Owner-cum-tenant farms", "Tenant farms", "Fragmented farms"])
with c2: then_now(["Land use", "Farms"], "Land (acres)", items=["Farm area (acres)", "Cultivated area (acres)", "Uncultivated area (acres)", "Cropped area (acres)", "Kharif crops area (acres)", "Rabi crops area (acres)"])
