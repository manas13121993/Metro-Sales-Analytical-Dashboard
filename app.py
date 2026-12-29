from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components
from backend import load, build_html

HERE = Path(__file__).parent
st.set_page_config(page_title="Metro Sales Analytical Dashboard", layout="wide")
up = st.file_uploader("Upload your Metro Tracker (.xlsx) to begin", type="xlsx")
if up is None:
    st.stop()
try:
    rows = load(up)
except Exception as e:
    st.error(f"Could not read this file. Check that it has the tracker's column headers. ({e})")
    st.stop()
if not rows:
    st.error("No order lines found in this file.")
    st.stop()
components.html(build_html(rows, HERE / "template.html"), height=2800, scrolling=True)
