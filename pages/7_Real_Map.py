import streamlit as st
import streamlit_folium
from algorithms.osmnx_map import get_real_street_graph, route_on_real_map
from ui_utils import apply_custom_css, check_auth

st.set_page_config(page_title="Real Map", page_icon="🌍", layout="wide")
apply_custom_css()
check_auth()

st.title("🌍 Real-World Geospatial Routing")
st.markdown("Uses the **OpenStreetMap API (OSMnx)** to download an actual city's street graph and calculate literal street-by-street shortest paths factoring in real speed limits and one-way roads.")

st.info("Loading a real street network takes a few seconds. We are using **Piedmont, California** as our demo city.")

@st.cache_resource(show_spinner="Downloading real street graph from OpenStreetMap...")
def load_osm_graph():
    return get_real_street_graph("Piedmont, California, USA")

try:
    G = load_osm_graph()
except Exception as e:
    st.error(f"Failed to load OpenStreetMap data. Ensure you have internet access. Error: {e}")
    st.stop()

nodes = list(G.nodes())

col1, col2 = st.columns(2)
start_node = col1.selectbox("Start Intersection (Node ID)", nodes, index=0)
end_node = col2.selectbox("Destination Intersection (Node ID)", nodes, index=len(nodes)//2)

if st.button("Calculate Real Street Route", use_container_width=True):
    with st.spinner("Calculating optimal route..."):
        try:
            m, travel_time = route_on_real_map(G, start_node, end_node)
        except ValueError as route_error:
            st.warning(str(route_error))
        except Exception as e:
            st.error(f"Unexpected routing error: {e}")
        else:
            st.success(f"Optimal route found! Estimated driving time: **{travel_time:.2f} minutes**.")
            streamlit_folium.st_folium(m, width=1000, height=500)
