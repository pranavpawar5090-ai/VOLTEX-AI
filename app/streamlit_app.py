import streamlit as st
import importlib.util
import sys
import os

sys.path.insert(0, os.getcwd())

st.set_page_config(
    page_title="VOLTEX AI",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
/* Hide sidebar */
[data-testid="collapsedControl"] { display: none !important; }
section[data-testid="stSidebar"]  { display: none !important; }
div[data-testid="stDecoration"]   { display: none !important; }

/* Inject logo INTO Streamlit's header bar */
header[data-testid="stHeader"]::before {
    content: "⚡  VOLTEX AI";
    position: absolute;
    left: 20px;
    top: 50%;
    transform: translateY(-50%);
    font-size: 1.1rem;
    font-weight: 900;
    color: #f5a623;
    letter-spacing: 3px;
    font-family: 'Segoe UI', sans-serif;
    text-shadow: 0 0 10px #f5a62366;
    z-index: 9999;
}

/* Page content padding */
.block-container {
    padding-top: 2rem !important;
    padding-left: 2rem !important;
    padding-right: 2rem !important;
    max-width: 100% !important;
}

/* ── NAV BUTTONS ── */
div[data-testid="stHorizontalBlock"] div[data-testid="stButton"] button {
    background: transparent !important;
    border: none !important;
    border-bottom: 2px solid transparent !important;
    border-radius: 0 !important;
    color: #6b7280 !important;
    font-size: 0.85rem !important;
    font-weight: 600 !important;
    padding: 10px 4px !important;
    letter-spacing: 0.3px !important;
    font-family: 'Segoe UI', sans-serif !important;
    box-shadow: none !important;
}
div[data-testid="stHorizontalBlock"] div[data-testid="stButton"] button:hover {
    color: #e5e7eb !important;
    border-bottom: 2px solid rgba(245,166,35,0.5) !important;
    background: transparent !important;
}

/* Nav divider */
.nav-divider {
    border: none;
    border-top: 1px solid rgba(245,166,35,0.25);
    margin: 0 0 1.5rem 0;
}
</style>
""", unsafe_allow_html=True)

# ── Session state ──────────────────────────────────────────────────────────────
if "active_page" not in st.session_state:
    st.session_state.active_page = "Dashboard"

pages_config = {
    "Dashboard":      {"icon": "🏠", "file": "app/pages/dashboard.py"},
    "Load Optimizer": {"icon": "🔧", "file": "app/pages/load_optimizer.py"},
    "Route Analyzer": {"icon": "📊", "file": "app/pages/route_analyzer.py"},
    "Reports":        {"icon": "📋", "file": "app/pages/reports.py"},
}
active = st.session_state.active_page
tab_names = list(pages_config.keys())
active_index = tab_names.index(active)

# ── Horizontal tab buttons ─────────────────────────────────────────────────────
cols = st.columns(len(tab_names))
for i, name in enumerate(tab_names):
    with cols[i]:
        icon = pages_config[name]["icon"]
        if st.button(f"{icon} {name}", key=f"btn_{name}", use_container_width=True):
            st.session_state.active_page = name
            st.rerun()

# Active tab highlight
st.markdown(f"""
<style>
div[data-testid="stHorizontalBlock"] > div:nth-child({active_index + 1}) button {{
    color: #f5a623 !important;
    border-bottom: 2px solid #f5a623 !important;
}}
</style>
""", unsafe_allow_html=True)

st.markdown('<hr class="nav-divider">', unsafe_allow_html=True)

# ── Load page ──────────────────────────────────────────────────────────────────
def run_page(filepath):
    spec = importlib.util.spec_from_file_location("page", filepath)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module

try:
    module = run_page(pages_config[active]["file"])
    module.show()
except FileNotFoundError:
    st.error(f"Page file not found: `{pages_config[active]['file']}`")
except Exception as e:
    st.error(f"Error loading page: {e}")
    st.exception(e)