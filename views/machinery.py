import streamlit as st, pandas as pd
from lib import *
facts, kpi, adm, geo = load(); sel = st.session_state["sel"]; r = row(kpi, sel["area"])
page_header(f"Machinery — {scope_label(sel)}", sel, "Tractors, tubewells and implements in use")
kpi_cards([("Tractors", fmt(r.tractors), "all ownership types", "🚜"), ("Tractor density", f"{r.tractors_per_1000_acres:.1f}", "per 1,000 cultivated acres", "📏"),
           ("Tubewells", fmt(r.tubewells), "", "🛢️"), ("Lift pumps", fmt(r.lift_pumps), "", "⛽")], trend=True)
section("Tractors and tubewells by district")
with sticky_bar("mc"):
    c0a, c0b = st.columns([1, 3])
    with c0a: what = st.segmented_control("Show", ["Tractors", "Tubewells"], default="Tractors", key="mc_pick") or "Tractors"
    with c0b: col, suf = norm_picker(what.lower(), "mc_norm")
c1, c2 = st.columns([3, 2])
with c1: map_or_note(district_frame(sel, kpi), col, f"{what} by district{suf}", what + suf, sel)
with c2: show(compare_chart(sel, kpi, col, what + suf))
section("Tractor fleet", "make and horse power")
m = get(facts, "8.2", area=sel["area"])
c1, c2 = st.columns(2)
with c1:
    mk = m[m.measure == "ALL TRACTORS"][["category", "value"]].rename(columns={"category": "make", "value": "tractors"})
    mk = mk[(mk.tractors > 0) & (mk.make != "TOTAL")]; mk["make"] = mk.make.str.title()
    show(hbar(mk, "tractors", "make", "Tractors by make", "Tractors"))
with c2:
    hp = m[m.measure.str.startswith("NUMBER OF TRACTORS WITH HORSE POWER") & (m.category != "TOTAL")].groupby("measure", observed=True).value.sum()
    hp.index = [i.split(" | ")[-1].replace("and Above", "+") + " HP" for i in hp.index]
    order = ["BELOW 45 HP", "45-55 HP", "56-65 HP", "66-99 HP", "100 + HP"]
    hp = hp.reindex([o for o in order if o in hp.index])
    show(vbar(hp.index, hp.values, "Tractors by horse power", "Tractors", colors="#e9822b", h=420))
section("Ownership and popular models")
x81 = get(facts, "8.1", area=sel["area"], category="TOTAL").drop_duplicates("measure", keep="first").set_index("measure").value
x812 = get(facts, "8.12", area=sel["area"], category="TOTAL").drop_duplicates("measure", keep="first").set_index("measure").value  # first block = tubewells
own = pd.DataFrame({"a": ["Tractors", "Tubewells"], "Individually": [x81.get("OWNED INDIVIDUALLY"), x812.get("OWNED INDIVIDUALLY")],
                    "Jointly": [x81.get("OWNED JOINTLY"), x812.get("OWNED JOINTLY")], "Co-operative": [x81.get("OWNED BY CO-OPERATIVE SOCIETIES"), x812.get("OWNED BY COOPERATIVE SOCIETIES")]})
BR = {"8.3": "Massey Ferguson", "8.4": "", "8.5": "Ford", "8.6": "IMT / Bull Power", "8.7": "Belarus", "8.8": "", "8.9": "", "8.10": ""}
mm = facts[facts.tid.isin(list(BR)) & (facts.admin == sel["area"]) & (facts.category == "TOTAL")].copy()
mm["measure"] = mm.measure.astype(str)
mm = mm[~mm.measure.str.contains("TOTAL") & (mm.value > 0)]
def mname(r):
    parts = r.measure.split(" | "); model = parts[-1].strip()
    brand = parts[0].replace("NUMBER OF ", "").replace(" TRACTORS", "").title() if len(parts) > 1 else BR.get(r.tid, "")
    brand = brand.replace("Fiat/Alghazi", "Fiat/Al-Ghazi").replace("New Holand", "New Holland")
    return f"{model} ({brand})" if brand and brand.lower() not in model.lower() else model
mm["model"] = mm.apply(mname, axis=1)
c1, c2 = st.columns([2, 3])
with c1: show(stacked(own, "a", ["Individually", "Jointly", "Co-operative"], ["Owned individually", "Owned jointly", "Co-operative societies"], "How tractors and tubewells are owned", h=300))
with c2: show(hbar(mm, "value", "model", "Most common tractor models — top 15", "Tractors", top=15, color="#e9822b"))
section("Tubewells and implements")
c1, c2 = st.columns(2)
with c1:
    dp = get(facts, "8.15", area=sel["area"], category="TOTAL"); dp = dp[dp.measure != "TOTAL TUBEWELLS"]
    show(vbar(dp.measure.astype(str).str.split(" | ").str[-1].str.replace("UPTO", "≤").str.replace(" & ABOVE", "+") + " ft", dp.value, "Tubewells by water-table depth at installation", "Tubewells", colors="#0e7490", h=440))
with c2:
    im = get(facts, "8.16", area=sel["area"])
    p = im.pivot_table(index="measure", columns="category", values="value", aggfunc="first", observed=True).fillna(0)
    p.index = [i.split(" | ")[-1].title() for i in p.index]
    p = p.loc[p.sum(axis=1).sort_values().index].reset_index().rename(columns={"index": "implement"})
    fig = stacked(p, "implement", [c for c in ["Owned", "Rented"] if c in p], [c for c in ["Owned", "Rented"] if c in p], "Ploughing implements used (owned vs rented)", pct_mode=False, h=480)
    tot = p[[c for c in ["Owned", "Rented"] if c in p]].sum(axis=1)
    fig.add_scatter(x=tot, y=p.implement, mode="text", text=[fmt(v) for v in tot], textposition="middle right", textfont=dict(color=TEXT, size=11.5), showlegend=False, hoverinfo="skip")
    fig.update_xaxes(range=[0, tot.max() * 1.2], showticklabels=False)
    show(fig)

section("Then vs now", "machinery in the previous census (2004) and 2024")
c1, c2 = st.columns(2)
with c1: then_now(["Tractors", "Tractors by make"], "Tractors")
with c2: then_now(["Implements owned"], "Implements")
