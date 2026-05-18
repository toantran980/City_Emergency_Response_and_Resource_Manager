import streamlit as st
from algorithms.searching import kmp_search
from algorithms.inverted_index import InvertedIndex
from ui_utils import apply_custom_css, check_auth

st.set_page_config(page_title="Log Search", page_icon="🔍", layout="wide")
apply_custom_css()
check_auth()

if "incidents" not in st.session_state:
    st.warning("Please load data from the Dashboard.")
    st.stop()

incidents = st.session_state["incidents"]

st.title("🔍 Search Incident Logs")
st.markdown("High-speed keyword search using the **Knuth-Morris-Pratt (KMP)** algorithm or an **Inverted Index**.")

search_method = st.radio("Search Algorithm:", ["KMP (Exact Substring Match)", "Inverted Index (Full Text Search)"], horizontal=True)
query = st.text_input("Enter keyword (e.g., 'fire', 'injury', 'wind', 'advisory')")

if st.button("Search Logs", use_container_width=True) or query:
    if query:
        results = []
        if "Inverted Index" in search_method:
            index = InvertedIndex()
            index.build_index(incidents)
            matched_incidents = index.search(query)
            for inc in matched_incidents:
                results.append(f"**{inc.id} ({inc.type} at {inc.zone})**: {inc.description}")
        else:
            for inc in incidents:
                matches = kmp_search(query, inc.description)
                if matches:
                    desc = inc.description
                    parts = []
                    last_idx = 0
                    for match_idx in matches:
                        parts.append(desc[last_idx:match_idx])
                        parts.append(f"<mark style='background-color: #fca5a5; color: #7f1d1d; border-radius: 3px; padding: 0 2px;'><b>{desc[match_idx:match_idx+len(query)]}</b></mark>")
                        last_idx = match_idx + len(query)
                    parts.append(desc[last_idx:])
                    colored_desc = "".join(parts)
                    results.append(f"**{inc.id} ({inc.type} at {inc.zone})**: {colored_desc}")
                
        if results:
            st.success(f"Found {len(results)} incidents matching '{query}'.")
            for res in results:
                st.markdown(f"<div style='background: rgba(255,255,255,0.05); padding: 10px; border-radius: 5px; margin-bottom: 5px;'>{res}</div>", unsafe_allow_html=True)
        else:
            st.warning("No matching logs found.")
