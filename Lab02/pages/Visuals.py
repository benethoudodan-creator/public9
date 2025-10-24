# This creates the page for displaying data visualizations.
# It should read data from both 'data.csv' and 'data.json' to create graphs.

import streamlit as st
import pandas as pd
import json
import os
from pathlib import Path

# PAGE CONFIGURATION
st.set_page_config(page_title="Visualizations", page_icon="📈")

# PAGE TITLE AND INFORMATION
st.title("Technology Expense Visuals 📈")
st.write("This page displays graphs based on the collected data.")

# ---------- CSV LOADING ----------
st.divider()
st.header("Load Data")

if os.path.exists("data.csv"):
    df = pd.read_csv("data.csv")
    st.dataframe(df)  # NEW
else:
    st.warning("data.csv not found")
    df = pd.DataFrame(columns=["Device", "Amount"])

# Also keep a separate variable used later as `data`
data = df.copy()

# ---------- JSON LOADING (robust, with try/except) ----------
def find_json_path() -> Path | None:
    """
    Look for data.json in common locations whether your app is in root or nested (e.g., Lab02/).
    Order: CWD, CWD/pages, script_dir, script_dir/pages, parent_of_script, parent/pages
    """
    cwd = Path.cwd()
    script_dir = Path(__file__).parent if "__file__" in globals() else cwd

    candidates = [
        cwd / "data.json",
        cwd / "pages" / "data.json",
        script_dir / "data.json",
        script_dir / "pages" / "data.json",
        script_dir.parent / "data.json",
        script_dir.parent / "pages" / "data.json",
    ]
    for p in candidates:
        if p.exists():
            return p
    return None

d_dict = {}
json_path = None

try:
    json_path = find_json_path()
    if json_path is None:
        st.warning("No data.json found. Place it at the repo root OR next to your page file (e.g., `pages/data.json`).")
    else:
        with open(json_path, "r") as f:
            d_dict = json.load(f)
        st.success(f"Loaded data.json from: `{json_path}`")  # NEW

except json.JSONDecodeError as e:
    st.error(f"data.json is invalid JSON. Fix the format. Details: {e}")
    d_dict = {}
except Exception as e:
    st.error(f"Unexpected error while loading data.json: {e}")
    d_dict = {}

st.info("CSV and JSON load complete.")  # NEW

# ---------- GRAPHS ----------
st.divider()
st.header("Graphs")

# GRAPH 1: STATIC GRAPH (CSV)
st.subheader("Bar Visuals of Technology expenses")
if not data.empty:
    st.bar_chart(data.set_index("Device")["Amount"], color="#00FF00")
    st.caption("This bar graph shows how much money the user spends when buying a device.")
else:
    st.warning("Placeholder for your first graph.")

# GRAPH 2: DYNAMIC GRAPH (CSV + multiselect + session_state)
st.subheader("Line Trends of money spent on Technology")

if data.empty:
    st.warning("Oops your graph isn't showing :(")
else:
    # Use session_state key string, not a Series
    if "selected_category" not in st.session_state:
        st.session_state.selected_category = []

    device_options = sorted(data["Device"].dropna().unique().tolist())
    # Default to one device if nothing chosen
    default_devices = st.session_state.selected_category or (device_options[:1] if device_options else [])

    st.session_state.selected_category = st.multiselect(
        "Choose a Device",
        options=device_options,
        default=default_devices
    )

    if st.session_state.selected_category:
        showdw = data[data["Device"].isin(st.session_state.selected_category)]
    else:
        showdw = data.iloc[0:0]

    if showdw.empty:
        st.warning("Oops your graph isn't showing :(")
    else:
        st.line_chart(showdw.set_index("Device")["Amount"])
        st.caption("This graph shows the line trends of amount spent per device. Use the multiselect to choose devices.")

# GRAPH 3: DYNAMIC GRAPH (JSON + radio + session_state)
st.subheader("Area chart of Money spent on technology")

if not d_dict or "data_points" not in d_dict:
    st.warning("Oops, where is the JSON?")
else:
    jdata = pd.DataFrame(d_dict.get("data_points", []))

    # Basic sanitation (no need for .columns checks since your JSON is fixed, but we coerce Amount to be safe)
    if not jdata.empty:
        jdata["Device"] = jdata["Device"].astype(str).str.strip()
        jdata["Amount"] = pd.to_numeric(jdata["Amount"], errors="coerce").fillna(0)  # NEW

        devices = sorted(jdata["Device"].unique().tolist())

        if "selected_device" not in st.session_state:
            st.session_state.selected_device = "ALL DEVICES"

        st.session_state.selected_device = st.radio(
            "Choose a Device",
            options=["ALL DEVICES"] + devices,
            index=0,
            key="selected_device"
        )

        if st.session_state.selected_device == "ALL DEVICES":
            # group ensures one row per device
            grouped = jdata.groupby("Device", as_index=True)["Amount"].sum().to_frame()
            if grouped.empty:
                st.warning("Where is the data??")
            else:
                st.area_chart(grouped)
        else:
            fdata = jdata[jdata["Device"] == st.session_state.selected_device][["Device", "Amount"]]
            if fdata.empty:
                st.warning("Where is the data??")
            else:
                st.bar_chart(fdata.set_index("Device")[["Amount"]])  # NEW

        st.caption("Select which technology you want to view.")
    else:
        st.warning("JSON loaded, but no data points found.")
