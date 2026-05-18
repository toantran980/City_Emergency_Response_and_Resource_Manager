import streamlit as st
import pandas as pd
from algorithms.scheduling import activity_selection, knapsack_scheduling
from ui_utils import apply_custom_css, check_auth

st.set_page_config(page_title="Scheduling", page_icon="⏰", layout="wide")
apply_custom_css()
check_auth()

if "incidents" not in st.session_state:
    st.warning("Please load data from the Dashboard.")
    st.stop()

incidents = st.session_state["incidents"]

st.title("⏰ Incident Scheduling & Allocation")
st.markdown("Maximize resource allocation using **Activity Selection** or **0/1 Knapsack** algorithms.")

method = st.radio("Select Optimization Method:", ["Activity Selection (Max non-overlapping incidents)", "0/1 Knapsack (Maximize priority value per shift)"])

if "Knapsack" in method:
    max_hours = st.slider("Maximum Shift Hours Available", min_value=1, max_value=24, value=8)
    if st.button("Optimize Shift Schedule", use_container_width=True):
        selected, total_val = knapsack_scheduling(incidents, max_hours)
        st.success(f"**Shift Optimized!** Maximum Priority Value Captured: {total_val}")
        
        sel_data = [{"Incident ID": inc.id, "Type": inc.type, "Zone": inc.zone, "Duration (hrs)": inc.duration, "Priority Level": inc.priority} for inc in selected]
        st.table(pd.DataFrame(sel_data))
else:
    st.info("Activity selection maximizes the raw number of incidents a single responder can complete without time overlaps.")
    if st.button("Optimize Non-Overlapping Schedule", use_container_width=True):
        selected = activity_selection(incidents)
        st.success(f"**Schedule Optimized!** {len(selected)} non-overlapping incidents assigned.")
        sel_data = [{"Incident ID": inc.id, "Type": inc.type, "Start Time": inc.start_time, "End Time": inc.end_time, "Zone": inc.zone} for inc in selected]
        st.table(pd.DataFrame(sel_data))
