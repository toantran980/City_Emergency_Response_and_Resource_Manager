import streamlit as st
import matplotlib.pyplot as plt
import pandas as pd
from algorithms.mst import kruskal
from visualizer import plot_city_map
from ui_utils import apply_custom_css, check_auth

st.set_page_config(page_title="Infrastructure", page_icon="🏗️", layout="wide")
apply_custom_css()
check_auth()

if "city" not in st.session_state:
    st.warning("Please load data from the Dashboard.")
    st.stop()

city = st.session_state["city"]

st.title("🏗️ Infrastructure Planning")
st.markdown("Optimize emergency coverage zones and strategic communication lines using **Kruskal's Algorithm**.")

if st.button("Generate Minimum Spanning Tree", use_container_width=True):
    mst, total_cost = kruskal(city)
    st.success(f"**Optimal Infrastructure Built.** Total Cost/Distance: {total_cost}")
    
    fig = plt.figure(figsize=(10, 6))
    fig.patch.set_facecolor('none')
    plot_city_map(city, mst_edges=mst)
    st.pyplot(fig)
    
    st.write("### New Infrastructure Connections")
    mst_df = pd.DataFrame(mst, columns=["From Zone", "To Zone", "Construction Cost"])
    st.dataframe(mst_df, use_container_width=True)
