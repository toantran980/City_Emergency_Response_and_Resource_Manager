import streamlit as st
import pandas as pd
from algorithms.compression import huffman_encoding
from ui_utils import apply_custom_css, check_auth

st.set_page_config(page_title="Log Compression", page_icon="🗜️", layout="wide")
apply_custom_css()
check_auth()

if "incidents" not in st.session_state:
    st.warning("Please load data from the Dashboard.")
    st.stop()

incidents = st.session_state["incidents"]

st.title("🗜️ Log Data Compression")
st.markdown("Compress textual incident logs to save database storage using **Huffman Coding**.")

if st.button("Run Compression Analysis", use_container_width=True):
    full_log = "\\n".join([f"{inc.id}: {inc.description}" for inc in incidents])
    encoded, codes = huffman_encoding(full_log)
    
    if encoded:
        orig_size = len(full_log) * 8
        comp_size = len(encoded)
        ratio = comp_size / orig_size
        
        col1, col2, col3 = st.columns(3)
        col1.metric("Original Size", f"{orig_size} bits")
        col2.metric("Compressed Size", f"{comp_size} bits")
        col3.metric("Space Saved", f"{(1 - ratio)*100:.1f}%")
        
        st.progress(ratio, text=f"Data compressed to {ratio*100:.1f}% of original size")
        
        st.markdown("### Encoded Binary Stream (Preview)")
        st.info(encoded[:200] + "..." if len(encoded) > 200 else encoded)
        
        with st.expander("View Huffman Dictionary Mapping"):
            dict_df = pd.DataFrame([{"Character": repr(k), "Binary Code": v} for k, v in codes.items()])
            st.dataframe(dict_df, use_container_width=True)
