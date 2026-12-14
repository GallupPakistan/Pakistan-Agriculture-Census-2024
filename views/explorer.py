import streamlit as st, pandas as pd
from lib import *
facts, kpi, adm, geo = load(); sel = st.session_state["sel"]
page_header("Data Explorer", sel, "Any of the 72 census tables for the selected area — values exactly as published by PBS")
cat = pd.read_parquet(os.path.join(DATA, "catalog.parquet"))
cat["s"] = cat.tid.str.split(".").apply(lambda x: int(x[0]) * 100 + int(x[1])); cat = cat.sort_values("s")
with sticky_bar("exp"):
    c1, c2 = st.columns([3, 2])
    with c1: t = st.selectbox("Table", cat.tid, format_func=lambda x: f"Table {x} — {cat.set_index('tid').title[x].title()}")
    with c2: lev = st.radio("Show", ["Selected area only", "Selected area + units below"], horizontal=True)
x = facts[facts.tid == t]
if lev == "Selected area only": x = x[x.admin == sel["area"]]
else:
    if sel["level"] == "Pakistan": x = x[x.level.isin(["Pakistan", "Province"])]
    elif sel["level"] == "Province": x = x[(x.province == sel["province"])]
    elif sel["level"] == "Division": x = x[(x.division == sel["division"])]
    else: x = x[x.admin == sel["area"]]
cats = list(dict.fromkeys(x.category.astype(str)))
pick = st.multiselect("Rows (category)", cats, default=cats[:1] if len(cats) > 12 else cats)
x = x[x.category.astype(str).isin(pick)]
w = x.pivot_table(index=["admin", "category"], columns="measure", values="value", aggfunc="first", observed=True, sort=False).reset_index()
w["admin"] = w.admin.astype(str).map(short); w = w.round(1)
st.dataframe(w, width="stretch", hide_index=True, height=520)
st.download_button("Download CSV", w.to_csv(index=False).encode(), f"agri_census_2024_table_{t}.csv", "text/csv")
if (x.check.astype(str) != "").any() and (x.check.notna()).any():
    st.warning("Some figures in this selection do not add up in PBS's own tables (e.g. district sum ≠ division value). They are shown as published.")
