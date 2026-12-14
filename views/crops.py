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
], trend=True)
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
DT = {"Wheat": ("6.9", "FARMS REPORTING WHEAT | NUMBER", "AREA UNDER WHEAT | TOTAL", "AREA UNDER WHEAT | IRRIGATED | AREA", None, None),
      "Rice": ("6.10", None, "FARMS REPORTING PADDY | ANY VARIETY | AREA", None, None, None),
      "Cotton": ("6.11", None, "AREA UNDER COTTON", None, None, None),
      "Maize": ("6.12", "FARMS REPORTING MAIZE | NUMBER", "AREA UNDER MAIZE | TOTAL", "AREA UNDER MAIZE | IRRIGATED | AREA", None, None),
      "Sugarcane": ("6.13", None, "AREA UNDER SUGARCANE", None, None, None),
      "Potato": ("6.14", "FARMS REPORTING | NUMBER", "AREA UNDER POTATOES | TOTAL", "AREA UNDER POTATOES | IRRIGATED", "AREA UNDER POTATOES | KHARIF", "AREA UNDER POTATOES | RABI"),
      "Oilseeds": ("6.15", "FARMS REPORTING | NUMBER", "AREA UNDER OIL-SEEDS | TOTAL", "AREA UNDER OIL-SEEDS | IRRIGATED", "AREA UNDER OIL-SEEDS | KHARIF", "AREA UNDER OIL-SEEDS | RABI"),
      "Fodder": ("6.16", "FARMS REPORTING | NUMBER", "AREA UNDER FODDERS | TOTAL", "AREA UNDER FODDERS | IRRIGATED", "AREA UNDER FODDERS | KHARIF", "AREA UNDER FODDERS | RABI"),
      "Vegetables": ("6.17", "FARMS REPORTING | NUMBER", "AREA UNDER VEGETABLES | TOTAL", "AREA UNDER VEGETABLES | IRRIGATED", "AREA UNDER VEGETABLES | KHARIF", "AREA UNDER VEGETABLES | RABI")}
tid_, mf, ma, mi, mk, mr = DT[crop]
cx = get(facts, tid_, area=sel["area"], category="TOTAL").drop_duplicates("measure", keep="first").set_index("measure").value
if tid_ in ("6.10", "6.11", "6.13"):
    fm = [m for m in cx.index if "FARMS REPORTING" in m and m.endswith("NUMBER")]
    mf = fm[0] if fm else None
    im = [m for m in cx.index if "IRRIGATED" in m and "UN-IRRIGATED" not in m and "PERCENT" not in m]
    mi = im[0] if im else None
v_area = cx.get(ma); v_f = cx.get(mf) if mf else None; v_i = cx.get(mi) if mi else None
cards = [(f"{crop} area", fmt(v_area), "acres", "🌾"),
         (f"Farms growing {crop.lower()}", fmt(v_f) if v_f is not None else "–", f"{pct(v_f / r.farms * 100, 0)} of all farms" if v_f else "", "🏡"),
         ("Irrigated", pct(v_i / v_area * 100, 0) if (v_i is not None and v_area) else "–", f"of {crop.lower()} area" if v_i is not None else "not reported for this crop", "💧"),
         ("Area per growing farm", f"{v_area / v_f:.1f} ac" if (v_f and v_area) else "–", "average", "📐")]
if crop == "Rice" and v_area:
    bas = cx.get("FARMS REPORTING PADDY | ONLY BASMATI | AREA", 0) + cx.get("FARMS REPORTING PADDY | MORE THAN ONE VARIETY | AREA BASMATI", 0)
    cards[2] = ("Basmati share", pct(bas / v_area * 100, 0), "of rice area", "🍚")
if mk and mr: cards[3] = ("Kharif / Rabi", f"{cx.get(mk, 0) / v_area * 100:.0f}% / {cx.get(mr, 0) / v_area * 100:.0f}%" if v_area else "–", "share of area by season", "🗓️")
kpi_cards(cards, trend=True)
c1, c2 = st.columns([3, 2])
with c1: map_or_note(district_frame(sel, kpi), col, f"{crop} area by district ({unit})", f"{crop} area", sel)
with c2: show(compare_chart(sel, kpi, col, f"{crop} ({unit})"))
if crop == "Rice":
    pv = get(facts, "6.10", area=sel["area"], category="TOTAL").drop_duplicates("measure", keep="first").set_index("measure").value
    v = pd.DataFrame({"variety": ["Basmati only", "IRRI only", "Other only", "Basmati (mixed farms)", "IRRI (mixed farms)", "Other (mixed farms)"],
        "acres": [pv.get("FARMS REPORTING PADDY | ONLY BASMATI | AREA"), pv.get("FARMS REPORTING PADDY | ONLY IRRI | AREA"), pv.get("FARMS REPORTING PADDY | ONLY OTHERS | AREA"),
                  pv.get("FARMS REPORTING PADDY | MORE THAN ONE VARIETY | AREA BASMATI"), pv.get("FARMS REPORTING PADDY | MORE THAN ONE VARIETY | AREA IRRI"), pv.get("FARMS REPORTING PADDY | MORE THAN ONE VARIETY | AREA OTHER")]})
    show(hbar(v.dropna(), "acres", "variety", "Paddy area by variety (acres)", "Acres"))
section("Kharif and Rabi crop mix", "share of each season's cropped area (%)")
def season_mix(tid, total_m, prefix):
    x = get(facts, tid, area=sel["area"], category="TOTAL")
    x = x[x.measure.astype(str).str.startswith(prefix)].copy()
    x["crop"] = x.measure.astype(str).str.replace(prefix, "", regex=False).str.replace(" | ", " – ").str.replace("FOR GRAIN", "").str.replace("KHARIF ", "").str.replace("RABI ", "").str.strip(" –").str.title()
    return x[x.value > 0]
c1, c2 = st.columns(2)
with c1: show(hbar(season_mix("6.7", "TOTAL KHARIF CROPS AREA", "CROP AREA AS PERCENT OF TOTAL KHARIF CROPS AREA | "), "value", "crop", "Kharif (summer) crops — % of Kharif area", "%", text_fmt=lambda v: f"{v:.1f}%", color="#e9822b"))
with c2: show(hbar(season_mix("6.8", "TOTAL RABI CROPS AREA", "CROP AREA AS PERCENT OF TOTAL RABI CROPS AREA | "), "value", "crop", "Rabi (winter) crops — % of Rabi area", "%", text_fmt=lambda v: f"{v:.1f}%"))
section("Fruit trees", "number of trees")
ft = get(facts, "6.4", area=sel["area"])
ft = ft[ft.measure == "NUMBER OF FRUIT TREES | TOTAL"][["category", "value"]].rename(columns={"category": "fruit", "value": "trees"})
ft = ft[ft.trees > 0]; ft["fruit"] = ft.fruit.str.title().str.replace("(2Nd Listing)", "(2nd listing)", regex=False)
show(hbar(ft, "trees", "fruit", "Fruit trees — top 12", "Trees", top=12, color="#c2410c"))
st.caption("More on fruits — by kind, bearing age and district — on the 🍊 Fruits & Orchards page.")

section("Then vs now", "crop areas in the previous census (2010) and 2024")
then_now(["Crops"], "Crop area (acres)")
