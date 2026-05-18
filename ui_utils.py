import streamlit as st

def apply_custom_css():
    st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;800&display=swap');

    html, body, [class*="css"]  {
        font-family: 'Outfit', sans-serif;
    }

    /* Main Background */
    .stApp {
        background: radial-gradient(circle at top left, #1a1a2e, #16213e, #0f3460) !important;
        background-attachment: fixed !important;
        color: #e0e0e0;
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background: rgba(22, 33, 62, 0.4) !important;
        backdrop-filter: blur(20px);
        border-right: 1px solid rgba(255,255,255,0.05);
    }
    
    /* Headings with Glowing Gradient */
    h1, h2, h3 {
        background: linear-gradient(90deg, #ff4b2b, #ff416c);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-family: 'Outfit', sans-serif;
        font-weight: 800 !important;
        letter-spacing: -0.5px;
    }
    
    /* Custom Glassmorphism Metric Cards */
    .glass-card {
        background: rgba(255, 255, 255, 0.03);
        backdrop-filter: blur(15px);
        border-radius: 20px;
        padding: 25px;
        border: 1px solid rgba(255, 255, 255, 0.05);
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.3);
        transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
        text-align: center;
        margin-bottom: 20px;
    }
    .glass-card:hover {
        transform: translateY(-8px);
        box-shadow: 0 15px 40px 0 rgba(255, 65, 108, 0.2);
        border: 1px solid rgba(255, 65, 108, 0.4);
    }
    .glass-card h3 {
        margin: 0;
        font-size: 1.2rem !important;
        background: none !important;
        -webkit-text-fill-color: #a0aabf !important;
        text-transform: uppercase;
        letter-spacing: 2px;
        font-weight: 600 !important;
    }
    .glass-card h2 {
        margin: 10px 0 0 0 !important;
        font-size: 3.5rem !important;
        background: linear-gradient(90deg, #00f3ff, #00ff9d) !important;
        -webkit-background-clip: text !important;
        -webkit-text-fill-color: transparent !important;
    }

    /* Animated Buttons */
    .stButton>button {
        background: linear-gradient(90deg, #ff416c 0%, #ff4b2b 100%);
        color: white;
        border-radius: 30px;
        border: none;
        padding: 0.6rem 2rem;
        box-shadow: 0 4px 15px rgba(255, 65, 108, 0.4);
        transition: all 0.3s ease;
        font-weight: 800;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    .stButton>button:hover {
        transform: translateY(-3px) scale(1.02);
        box-shadow: 0 10px 25px rgba(255, 65, 108, 0.6);
        color: white;
    }
    
    /* Tables */
    [data-testid="stDataFrame"] {
        border-radius: 15px;
        overflow: hidden;
        border: 1px solid rgba(255,255,255,0.05);
    }
</style>
    """, unsafe_allow_html=True)

def check_auth():
    if not st.session_state.get("auth_enabled", True):
        return

    if not st.session_state.get("authentication_status"):
        st.warning("Please login from the main Dashboard page first.")
        st.stop()
