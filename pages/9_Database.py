import streamlit as st
import pandas as pd
from database import save_incidents_to_db, load_incidents_from_db
from ui_utils import apply_custom_css, check_auth

st.set_page_config(page_title="Database Archive", page_icon="🗄️", layout="wide")
apply_custom_css()
check_auth()

if "incidents" not in st.session_state:
    st.warning("Please load data from the Dashboard.")
    st.stop()

incidents = st.session_state["incidents"]

st.title("🗄️ Database Archive")
st.markdown(
    "Store and retrieve resolved incidents using **MongoDB**. "
    "Incident descriptions are automatically compressed using **Huffman Coding** "
    "before being sent to the Mongo cluster to drastically save on storage costs!"
)

col1, col2 = st.columns(2)

with col1:
    st.subheader("Save Current Incidents")
    if st.button("Archive to MongoDB Database", use_container_width=True):
        try:
            saved = save_incidents_to_db(incidents)
            st.success(f"Successfully compressed and archived {saved} incidents to MongoDB (`emergency_db`)!")
        except Exception as e:
            st.error(f"Failed to connect to MongoDB: {e}")
            st.info(
                "Make sure you have MongoDB running locally, or update the `MONGO_URI` "
                "in `database.py` with your free Atlas connection string."
            )

with col2:
    st.subheader("Load Historical Incidents")
    if st.button("Fetch from MongoDB Database", use_container_width=True):
        try:
            loaded = load_incidents_from_db()
            if loaded:
                st.success(
                    f"Successfully retrieved and decompressed {len(loaded)} historical incidents from MongoDB!"
                )
                data = [
                    {"ID": i.id, "Type": i.type, "Zone": i.zone, "Priority": i.priority, "Description": i.description}
                    for i in loaded
                ]
                st.dataframe(pd.DataFrame(data), use_container_width=True)
            else:
                st.warning("Database is currently empty.")
        except Exception as e:
            st.error(f"Failed to connect to MongoDB: {e}")
            st.info(
                "Make sure you have MongoDB running locally, or update the `MONGO_URI` "
                "in `database.py` with your free Atlas connection string."
            )
