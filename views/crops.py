import streamlit as st, pandas as pd
from lib import *
facts, kpi, adm, geo = load(); sel = st.session_state["sel"]; r = row(kpi, sel["area"])
page_header(f"Crops — {scope_label(sel)}", sel, "What is grown, where, and in which season")
@st.cache_data
def crop_mix():
    x = facts[(facts.tid == "6.5") & (facts.category == "TOTAL")]
    p = x.pivot_table(index="admin", columns="measure", values="value", aggfunc="first", observed=True)
    tot = p["TOTAL CROPPED AREA"]; out = {}
    for m in p.columns:
        if m.startswith("CROPS AREA AS PERCENT OF TOTAL CROPPED AREA | "):
            name = m.split(" | ", 1)[1].replace("MAIZE FOR GRAIN | ", "Maize (").title()
            name = name + ")" if name.startswith("Maize (") else name
            out[name.replace("Barely", "Barley").replace("Rice/ Paddy", "Rice / paddy").replace("Jawar / Bajra For Grain", "Jowar / bajra")] = p[m] * tot / 100
    return pd.DataFrame(out)
CM = crop_mix()
kpi_cards([
    ("Cropped area", fmt(r.cropped_area), "acres, all seasons", "🌾"),
    ("Cropping intensity", pct(r.cropping_intensity, 0), "cropped ÷ cultivated area", "🔁"),
    ("Wheat", fmt(r.wheat_area), "acres", "🌾"), ("Rice", fmt(r.rice_area), "acres", "🍚"),
    ("Cotton", fmt(r.cotton_area), "acres", "☁️"), ("Sugarcane", fmt(r.sugarcane_area), "acres", "🎋"),
    ("Maize", fmt(r.maize_area), "acres", "🌽"), ("Tunnel farming", fmt(r.tunnel_farms), f"farms · {fmt(r.tunnel_area)} acres", "⛺"),
])
section("Crop mix and seasons")
c1, c2 = st.columns([3, 2])
with c1:
    if sel["area"] in CM.index:
        d = CM.loc[sel["area"]].rename_axis("crop").reset_index(name="acres"); d = d[d.acres > 0]
        show(hbar(d, "acres", "crop", "Area by crop (acres)", "Acres"))
        st.caption("Derived from PBS's crop shares of total cropped area (Table 6.5).")
with c2:
    show(vbar(["Kharif", "Rabi", "Orchards"], [r.kharif_area, r.rabi_area, r.orchard_area], "Cropped area by season (acres)", None, colors=["#e9822b", "#1b7f5b", "#7c3aed"], h=420))
section("Crop by district", "choose a crop")
CROPS = {"Wheat": "wheat_area", "Rice": "rice_area", "Cotton": "cotton_area", "Sugarcane": "sugarcane_area", "Maize": "maize_area",
         "Fodder": "fodder_area", "Vegetables": "vegetable_area", "Potato": "potato_area", "Oilseeds": "oilseed_area"}
with sticky_bar("crop"):
    crop = st.segmented_control("Crop", list(CROPS), default="Wheat", key="crop_pick") or "Wheat"
    col = CROPS[crop]
    col, suf = norm_picker(col, "crop_norm")
unit = "% of cropped area" if col.startswith("share_") else "acres"
c1, c2 = st.columns([3, 2])
with c1: map_or_note(district_frame(sel, kpi), col, f"{crop} area by district ({unit})", f"{crop} area", sel)
with c2: show(compare_chart(sel, kpi, col, f"{crop} ({unit})"))
if crop == "Rice":
    pv = get(facts, "6.10", area=sel["area"], category="TOTAL").set_index("measure").value
    v = pd.DataFrame({"variety": ["Basmati only", "IRRI only", "Other only", "Basmati (mixed farms)", "IRRI (mixed farms)", "Other (mixed farms)"],
        "acres": [pv.get("FARMS REPORTING PADDY | ONLY BASMATI | AREA"), pv.get("FARMS REPORTING PADDY | ONLY IRRI | AREA"), pv.get("FARMS REPORTING PADDY | ONLY OTHERS | AREA"),
                  pv.get("FARMS REPORTING PADDY | MORE THAN ONE VARIETY | AREA BASMATI"), pv.get("FARMS REPORTING PADDY | MORE THAN ONE VARIETY | AREA IRRI"), pv.get("FARMS REPORTING PADDY | MORE THAN ONE VARIETY | AREA OTHER")]})
    show(hbar(v.dropna(), "acres", "variety", "Paddy area by variety (acres)", "Acres"))
section("Fruit trees", "number of trees")
ft = get(facts, "6.4", area=sel["area"])
ft = ft[ft.measure == "NUMBER OF FRUIT TREES | TOTAL"][["category", "value"]].rename(columns={"category": "fruit", "value": "trees"})
ft = ft[ft.trees > 0]; ft["fruit"] = ft.fruit.str.title().str.replace("(2Nd Listing)", "(2nd listing)", regex=False)
show(hbar(ft, "trees", "fruit", "Fruit trees — top 12", "Trees", top=12, color="#c2410c"))
st.caption("Grapes and banana are reported as area, not tree counts. PBS lists 'Plum' twice in Table 6.4; the second listing is shown separately.")
table_toggle(ft.sort_values("trees", ascending=False).round(0), "t_fruit")
