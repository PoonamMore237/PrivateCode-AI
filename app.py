import streamlit as st

from config import DEFAULT_MODEL
from core.ollama_client import OllamaClient
from database.db_manager import DatabaseManager
from ui.pages import (
    dashboard_page,
    chat_page,
    codebase_page,
    generator_page,
    debugger_page,
    testing_page,
    privacy_page,
)
from ui.about import about_page

st.set_page_config(page_title="PrivateCode AI", page_icon="PC", layout="wide")

st.markdown(
    """
    <style>
    .stApp { background-color: #0b1220; color: #e6edf7; }
    [data-testid="stSidebar"] { background-color: #111827; }
    .stButton > button { border-radius: 8px; border: 1px solid #2563eb; }
    </style>
    """,
    unsafe_allow_html=True,
)

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "project_folder" not in st.session_state:
    st.session_state.project_folder = ""
if "project_root" not in st.session_state:
    st.session_state.project_root = ""

client = OllamaClient(model=DEFAULT_MODEL)
db = DatabaseManager()

with st.sidebar:
    st.markdown("## PrivateCode AI")
    st.caption("Local coding intelligence")
    page = st.radio(
        "Navigation",
        [
            "Dashboard",
            "AI Coding Assistant",
            "Private Codebase Chat",
            "Code Generator",
            "Debugging Assistant",
            "Unit Test Generator",
            "Privacy & Security",
            "About Project",
        ],
        label_visibility="collapsed",
        index=0,
    )

if st.session_state.get("nav_page"):
    page = st.session_state.pop("nav_page")

if page == "Dashboard":
    dashboard_page(client, db)
elif page == "AI Coding Assistant":
    chat_page(client)
elif page == "Private Codebase Chat":
    codebase_page(client, db)
elif page == "Code Generator":
    generator_page(client)
elif page == "Debugging Assistant":
    debugger_page(client)
elif page == "Unit Test Generator":
    testing_page(client)
elif page == "Privacy & Security":
    privacy_page(client, db)
else:
    about_page()
