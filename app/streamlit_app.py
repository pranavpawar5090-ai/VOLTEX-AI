# VOLTEX AI — Main Streamlit App
import streamlit as st
import sys
import os

sys.path.insert(0, os.getcwd())

st.set_page_config(
    page_title="VOLTEX AI",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.sidebar.title("⚡ VOLTEX AI")
st.sidebar.markdown("Vehicle Optimization & Load Transfer using Explainable AI")
st.sidebar.markdown("---")

page = st.sidebar.radio(
    "Go to:",
    ["🏠 Dashboard", "🔧 Load Optimizer", "📊 Route Analyzer", "📋 Reports"]
)

st.sidebar.markdown("---")
st.sidebar.markdown("**VOLTEX AI v1.0**")

def run_page(filepath):
    namespace = {"__name__": "__main__"}
    exec(open(filepath, encoding="utf-8").read(), namespace)
    namespace["show"]()

if page == "🏠 Dashboard":
    run_page("app/pages/dashboard.py")
elif page == "🔧 Load Optimizer":
    run_page("app/pages/load_optimizer.py")
elif page == "📊 Route Analyzer":
    run_page("app/pages/route_analyzer.py")
elif page == "📋 Reports":
    run_page("app/pages/reports.py")