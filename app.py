import os
import json
import hashlib
import hmac
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

plt.is_streamlit = True  # Signal to visualizer it is running under Streamlit

from data_generator import create_sample_city, create_sample_incidents, create_sample_resources, fetch_real_data
from visualizer import plot_city_map
from ui_utils import apply_custom_css
from streamlit_autorefresh import st_autorefresh


def env_flag(name: str, default: bool) -> bool:
    raw = os.getenv(name)
    if raw is None:
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


def _accounts_file() -> str:
    default_path = os.path.join(os.path.dirname(__file__), "accounts.json")
    return os.getenv("AUTH_ACCOUNTS_FILE", default_path)


def _load_accounts() -> dict:
    path = _accounts_file()
    if not os.path.exists(path):
        return {}

    try:
        with open(path, "r", encoding="utf-8") as f:
            payload = json.load(f)
    except (json.JSONDecodeError, OSError):
        return {}

    if not isinstance(payload, dict):
        return {}

    usernames = payload.get("usernames", {})
    return usernames if isinstance(usernames, dict) else {}


def _save_accounts(accounts: dict) -> None:
    path = _accounts_file()
    payload = {"usernames": accounts}
    tmp_path = f"{path}.tmp"
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(tmp_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2)
    os.replace(tmp_path, path)


def _hash_password(password: str) -> str:
    salt = os.urandom(16)
    iterations = 200_000
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)
    return f"pbkdf2_sha256${iterations}${salt.hex()}${digest.hex()}"


def _verify_password(password: str, encoded: str) -> bool:
    try:
        algo, iters_str, salt_hex, digest_hex = encoded.split("$", 3)
        if algo != "pbkdf2_sha256":
            return False
        iterations = int(iters_str)
        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(digest_hex)
    except (ValueError, TypeError):
        return False

    candidate = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)
    return hmac.compare_digest(candidate, expected)


def render_auth_ui() -> None:
    if "authentication_status" not in st.session_state:
        st.session_state["authentication_status"] = False

    st.title("🚨 City Emergency Response System")

    login_tab, register_tab = st.tabs(["Login", "Register"])

    with login_tab:
        with st.form("login_form", clear_on_submit=False):
            username = st.text_input("Username").strip()
            password = st.text_input("Password", type="password")
            submit_login = st.form_submit_button("Login", use_container_width=True)

        if submit_login:
            accounts = _load_accounts()
            user = accounts.get(username)
            if not user or not _verify_password(password, user.get("password", "")):
                st.error("Username/password is incorrect")
            else:
                st.session_state["name"] = user.get("name", username)
                st.session_state["username"] = username
                st.session_state["authentication_status"] = True
                st.success("Login successful.")
                st.rerun()

    with register_tab:
        with st.form("register_form", clear_on_submit=True):
            full_name = st.text_input("Display Name").strip()
            new_username = st.text_input("New Username").strip()
            new_password = st.text_input("New Password", type="password")
            confirm_password = st.text_input("Confirm Password", type="password")
            submit_register = st.form_submit_button("Create Account", use_container_width=True)

        if submit_register:
            if not full_name:
                st.error("Display Name is required.")
            elif not new_username:
                st.error("Username is required.")
            elif len(new_password) < 6:
                st.error("Password must be at least 6 characters.")
            elif new_password != confirm_password:
                st.error("Passwords do not match.")
            else:
                accounts = _load_accounts()
                if new_username in accounts:
                    st.error("That username already exists.")
                else:
                    accounts[new_username] = {
                        "name": full_name,
                        "password": _hash_password(new_password),
                    }
                    _save_accounts(accounts)
                    st.success("Account created. You can now log in.")

# --- Page Configuration ---
st.set_page_config(page_title="City Emergency Dashboard", page_icon="🚨", layout="wide")
apply_custom_css()

auth_enabled = env_flag("AUTH_ENABLED", True)
st.session_state["auth_enabled"] = auth_enabled

if not auth_enabled:
    st.session_state["authentication_status"] = True
    st.session_state.setdefault("name", "Guest")
    st.session_state.setdefault("username", "guest")
    st.title("🚨 City Emergency Response System")
    st.info("Authentication is disabled (demo mode). Set AUTH_ENABLED=true to require login.")
else:
    render_auth_ui()
    if not st.session_state.get("authentication_status"):
        st.info("Please log in or create an account to access the Operations Center.")
        st.stop()

# --- Real-Time Background Poller (refreshes cached data every 30 s) ---
st_autorefresh(interval=30_000, limit=None, key="live_api_poller")

# --- Sidebar controls ---
st.sidebar.title("🚨 Operations Center")
use_real_data = st.sidebar.toggle(
    "🌐 Use LIVE Emergency Data (NWS API)",
    value=False,
    help="Connects to the National Weather Service API to fetch real, live emergency alerts across the US!",
)

@st.cache_data(ttl=60, show_spinner=False)
def load_application_data(use_live: bool):
    if use_live:
        return fetch_real_data()
    return create_sample_city(), create_sample_incidents(), create_sample_resources()

city, incidents, resources = load_application_data(use_real_data)

# Persist data for all child pages
st.session_state["city"] = city
st.session_state["incidents"] = incidents
st.session_state["resources"] = resources

st.sidebar.markdown("---")
if auth_enabled:
    st.sidebar.caption(f"Signed in as: {st.session_state.get('name', 'User')}")
    if st.sidebar.button("Logout", use_container_width=True):
        st.session_state["authentication_status"] = False
        st.session_state.pop("name", None)
        st.session_state.pop("username", None)
        st.rerun()
else:
    st.sidebar.caption("Demo mode: authentication disabled")
st.sidebar.markdown("---")
st.sidebar.markdown("### System Status")
st.sidebar.success("All Systems Operational")

# --- Dashboard Overview ---
st.title("⚡ Operations Dashboard")
st.markdown(
    "Welcome to the unified operations center. "
    "This system leverages advanced algorithms to optimise emergency response."
)

col1, col2, col3 = st.columns(3)
with col1:
    st.markdown(
        f'<div class="glass-card"><h3>Active Incidents</h3><h2>{len(incidents)}</h2></div>',
        unsafe_allow_html=True,
    )
with col2:
    st.markdown(
        f'<div class="glass-card"><h3>Available Responders</h3><h2>{len(resources)}</h2></div>',
        unsafe_allow_html=True,
    )
with col3:
    st.markdown(
        f'<div class="glass-card"><h3>Zones Monitored</h3><h2>{len(city.nodes)}</h2></div>',
        unsafe_allow_html=True,
    )

st.markdown("---")
st.subheader("Current City Overview")
fig = plt.figure(figsize=(12, 7))
fig.patch.set_facecolor("none")
plot_city_map(city)
st.pyplot(fig)