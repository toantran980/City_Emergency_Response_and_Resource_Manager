import streamlit as st
import matplotlib.pyplot as plt
from algorithms.routing import dijkstra, a_star_search
from visualizer import plot_city_map
from ui_utils import apply_custom_css, check_auth

st.set_page_config(page_title="Routing", page_icon="🚑", layout="wide")
apply_custom_css()
check_auth()

if "city" not in st.session_state:
    st.warning("Please load data from the Dashboard.")
    st.stop()

city = st.session_state["city"]

st.title("🚑 Emergency Vehicle Routing")
st.markdown("Find the absolute shortest path for emergency vehicles using **Dijkstra's Algorithm** or **A* Search**.")

col1, col2 = st.columns(2)
zones = list(city.nodes)
start_node = col1.selectbox("Start Zone", zones, index=0)
end_node = col2.selectbox("Destination Zone", zones, index=len(zones)-1 if len(zones)>0 else 0)

algo = st.radio("Routing Algorithm:", ["Dijkstra's Algorithm", "A* Search (Heuristic-based)"], horizontal=True)

if st.button("Calculate Route", use_container_width=True):
    if "A*" in algo:
        path, cost = a_star_search(city, start_node, end_node)
    else:
        path, cost = dijkstra(city, start_node, end_node)
        
    if path:
        st.success(f"**Optimal Route found using {algo.split()[0]}!** Estimated Travel Time: {cost:.2f} mins")
        st.info(" ➔ ".join(path))
        
        fig = plt.figure(figsize=(10, 6))
        fig.patch.set_facecolor('none')
        plot_city_map(city, highlight_path=path)
        st.pyplot(fig)
    else:
        st.error("No valid path found.")
