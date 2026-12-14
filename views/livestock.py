import streamlit as st, pandas as pd
from lib import *
facts, kpi, adm, geo = load(); sel = st.session_state["sel"]; r = row(kpi, sel["area"])
page_header(f"Livestock — {scope_label(sel)}", sel, "Animals, breeds and herd sizes")
kpi_cards([("Cattle", fmt(r.cattle), "heads", "🐄"), ("Buffaloes", fmt(r.buffaloes), "heads", "🐃"), ("Goats", fmt(r.goats), "heads", "🐐"), ("Sheep", fmt(r.sheep), "heads", "🐑"),
           ("Camels", fmt(r.camels), "heads", "🐪"), ("Asses", fmt(r.asses), "heads", "🫏"), ("Horses + mules", fmt(r.horses + r.mules), "heads", "🐎"),
           ("Milch cows & buffaloes", fmt(r.milch_animals), "in households reporting milch animals", "🥛")], trend=True)
section("Where are the animals?", "choose an animal")
SP = {"Cattle": "cattle", "Buffaloes": "buffaloes", "Goats": "goats", "Sheep": "sheep", "Camels": "camels", "Asses": "asses", "Horses": "horses", "Mules": "mules"}
with sticky_bar("ls"):
    sp = st.segmented_control("Animal", list(SP), default="Cattle", key="ls_pick") or "Cattle"
    col0 = SP[sp]
    col, suf = norm_picker(col0, "ls_norm")
c1, c2 = st.columns([3, 2])
with c1: map_or_note(district_frame(sel, kpi), col, f"{sp} by district{suf}", sp + suf, sel)
with c2: show(compare_chart(sel, kpi, col, sp + suf))
section("Milk animals", "households keeping milch cows and buffaloes (Table 7.9)")
x79 = get(facts, "7.9", area=sel["area"], category="TOTAL").drop_duplicates("measure", keep="first").set_index("measure").value
hh_f, hh_n = x79.get("TOTAL MILCH COWS AND BUFFALOES | NO.OF HH REPORTING | FARM HOUSEHOLD"), x79.get("TOTAL MILCH COWS AND BUFFALOES | NO.OF HH REPORTING | NON FARM HOUSEHO")
if hh_n is None: hh_n = next((v for m, v in x79.items() if "NON FARM" in m), None)
kpi_cards([("Households with milch animals", fmt(x79.get("TOTAL MILCH COWS AND BUFFALOES | NO.OF HH REPORTING | TOTAL")), "", "🏠"),
           ("…of which non-farm households", pct(hh_n / (hh_f + hh_n) * 100, 0) if (hh_f and hh_n) else "–", f"{fmt(hh_n)} households without a farm", "🏘️"),
           ("Milch cows only", fmt(x79.get("MILCH COWS ONLY | NO.OF ANIMALS")), f"in {fmt(x79.get('MILCH COWS ONLY | NO.OF HOUSEHOLD REPORTING'))} households", "🐄"),
           ("Milch buffaloes only", fmt(x79.get("MILCH BUFFALOES ONLY | NO.OF ANIMALS")), f"in {fmt(x79.get('MILCH BUFFALOES ONLY | NO.OF HOUSEHOLD REPORTING'))} households", "🐃")])
yk = get(facts, "7.14", area=sel["area"], category="TOTAL").drop_duplicates("measure", keep="first").set_index("measure").value
if yk.get("TOTAL YAKS/DZO/DZOMO | NUMBER OF ANIMALS", 0) and yk.get("TOTAL YAKS/DZO/DZOMO | NUMBER OF ANIMALS", 0) > 0:
    insight(f"{scope_label(sel)} also has <b>{fmt(yk['TOTAL YAKS/DZO/DZOMO | NUMBER OF ANIMALS'])}</b> yaks / dzo kept by <b>{fmt(yk.get('TOTAL YAKS/DZO/DZOMO | NUMBER OF HOUSEHOLD REPORTING'))}</b> households (mountain districts of KP, Table 7.14).")
BT = {"Cattle": "7.10", "Buffaloes": "7.11", "Sheep": "7.12", "Goats": "7.13"}
HT = {"Cattle": "7.2", "Buffaloes": "7.3", "Sheep": "7.4", "Goats": "7.5"}
if sp in BT:
    section(f"{sp}: breeds and herd sizes")
    c1, c2 = st.columns(2)
    b = get(facts, BT[sp], area=sel["area"])
    cand = [m for m in b.measure.unique() if m.endswith("| TOTAL") and "%" not in m]
    if cand:
        b = b[(b.measure == cand[0]) & (b.category != "TOTAL")][["category", "value"]].rename(columns={"category": "breed", "value": "animals"})
        b["breed"] = b.breed.str.title()
        with c1: show(hbar(b[b.animals > 0], "animals", "breed", f"{sp} by breed — top 12", "Animals", top=12, color="#7c3aed"))
    h = get(facts, HT[sp], area=sel["area"])
    hm = [m for m in h.measure.unique() if "NUMBER OF HO" in m and m.endswith("| TOTAL")]
    if hm:
        hh = h[(h.measure == hm[0]) & (h.category != "TOTAL")][["category", "value"]]
        with c2: show(vbar(hh.category.str.title().str.replace(" Animals", "").str.replace(f" {sp}", "", case=False), hh.value, f"Households keeping {sp.lower()}, by herd size", "Households", h=420))

section("Then vs now", "livestock in the previous census (2006) and 2024")
then_now(["Cattle", "Buffaloes", "Sheep", "Goats", "Draught animals"], "Animals (heads)", items=["Total cattle", "In-milk cows", "Total buffaloes", "In-milk buffaloes", "Total sheep", "Total goats", "Camels", "Horses", "Mules", "Asses"])
