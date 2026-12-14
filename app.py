import os
import streamlit as st
st.set_page_config(page_title="Pakistan Agricultural Census 2024 Dashboard | GPDA", page_icon="🌾", layout="wide")
from lib import sidebar_filters, inject_css

inject_css()
P = lambda f, t, i, **k: st.Page(f"views/{f}.py", title=t, icon=i, **k)
pages = {
    "Summary": [P("findings", "Key Findings", "⭐", default=True), P("overview", "Overview", "🏠"), P("provinces", "Provinces at a Glance", "🗺️"), P("trends", "Trends since last census", "📈")],
    "Themes": [P("farms", "Farms & Land", "🌱"), P("irrigation", "Irrigation", "💧"), P("crops", "Crops", "🌾"), P("fruits", "Fruits & Orchards", "🍊"), P("livestock", "Livestock", "🐄"), P("machinery", "Machinery", "🚜")],
    "Analysis": [P("analysis", "Deep-dive Analysis", "🔬"), P("compare", "Compare Areas", "⚖️"), P("district", "District Profile", "📋")],
    "Data": [P("explorer", "Data Explorer", "🔎"), P("about", "About & Glossary", "ℹ️")],
}
st.logo(os.path.join(os.path.dirname(__file__), "data", "logo.png"), size="large")
nav = st.navigation(pages, position="sidebar", expanded=True)
st.session_state["sel"] = sidebar_filters()
nav.run()
