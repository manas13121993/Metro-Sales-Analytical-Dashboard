from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components
from backend import load, build_html

HERE = Path(__file__).parent
st.set_page_config(page_title="Metro Sales Analytical Dashboard", layout="wide")
up = st.sidebar.file_uploader("Upload the latest Metro Tracker (.xlsx)", type="xlsx")
sample = HERE / "Metro_Tracker.xlsx"
if up is None and not sample.exists():
    st.title("Metro Sales Analytical Dashboard")
    st.info("Upload your tracker in the sidebar to see the dashboard.")
    st.stop()
try:
    rows = load(up or sample)
except Exception as e:
    st.error(f"Could not read this file. Check that it has the tracker's column headers. ({e})")
    st.stop()
components.html(build_html(rows, HERE / "template.html"), height=2800, scrolling=True)
