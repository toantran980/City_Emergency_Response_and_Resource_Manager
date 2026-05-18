import streamlit as st
import pandas as pd
from algorithms.sorting import merge_sort_incidents
from ui_utils import apply_custom_css, check_auth

st.set_page_config(page_title="Prioritization", page_icon="📋", layout="wide")
apply_custom_css()
check_auth()

if "incidents" not in st.session_state:
    st.warning("Please load data from the Dashboard.")
    st.stop()

incidents = st.session_state["incidents"]

st.title("📋 Prioritized Incident Report")
st.markdown("Real-time sorting of active incidents using **Merge Sort**.")

sort_by = st.selectbox("Sort Incidents By:", ["Priority (High to Low)", "Priority (Low to High)", "Start Time"])

if st.button("Generate Sorted Report", use_container_width=True):
    if sort_by == "Priority (High to Low)":
        sorted_incs = merge_sort_incidents(incidents, key='priority', reverse=True)
    elif sort_by == "Priority (Low to High)":
        sorted_incs = merge_sort_incidents(incidents, key='priority', reverse=False)
    else:
        sorted_incs = merge_sort_incidents(incidents, key='start_time', reverse=False)
        
    data = [{"ID": i.id, "Priority": i.priority, "Type": i.type, "Zone": i.zone, "Duration": i.duration, "Description": i.description} for i in sorted_incs]
    
    # Color code based on priority if sorted by priority
    def highlight_prio(row):
        if row['Priority'] >= 4:
            return ['background-color: rgba(239, 68, 68, 0.2)'] * len(row)
        elif row['Priority'] == 3:
            return ['background-color: rgba(245, 158, 11, 0.2)'] * len(row)
        else:
            return [''] * len(row)
            
    df = pd.DataFrame(data)
    st.dataframe(df.style.apply(highlight_prio, axis=1), use_container_width=True)
