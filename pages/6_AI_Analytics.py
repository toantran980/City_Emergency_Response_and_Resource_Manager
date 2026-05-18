import streamlit as st
import pandas as pd
from algorithms.ml import predict_priority_nlp, predictive_prepositioning
from ui_utils import apply_custom_css, check_auth

st.set_page_config(page_title="AI Analytics", page_icon="🤖", layout="wide")
apply_custom_css()
check_auth()

if "incidents" not in st.session_state or "resources" not in st.session_state:
    st.warning("Please load data from the Dashboard.")
    st.stop()

incidents = st.session_state["incidents"]
resources = st.session_state["resources"]

st.title("🤖 AI & Predictive Analytics")
st.markdown("Use Machine Learning to analyze textual data and proactively position resources.")

st.subheader("1. AI Priority Dispatcher (NLP)")
st.markdown("Type a mock 911 dispatch call. Our trained **Scikit-Learn NLP model** will instantly analyze the text and predict the severity of the emergency (1-5).")

mock_call = st.text_area("911 Call Description:", "massive fire breaking out in the downtown apartment building")
if st.button("Predict Incident Priority", use_container_width=True):
    predicted_priority = predict_priority_nlp(mock_call)
    st.success(f"**AI Predicted Priority:** Level {predicted_priority} / 5")
    if predicted_priority >= 4:
        st.warning("⚠️ High severity incident detected! Recommending immediate multi-unit dispatch.")
        
st.markdown("---")
st.subheader("2. Predictive Pre-positioning")
st.markdown("Analyzing active emergency hotspots to proactively deploy vehicles *before* the next call comes in.")

if st.button("Generate Deployment Plan", use_container_width=True):
    recs = predictive_prepositioning(incidents, resources)
    if recs:
        st.dataframe(pd.DataFrame(recs), use_container_width=True)
        st.success("Pre-positioning orders generated successfully.")
    else:
        st.info("Not enough data to generate recommendations.")
