"""TechTriage: an AI copilot for Stanford Student Technical Support staff.

Run: streamlit run app.py
"""
import streamlit as st

st.set_page_config(page_title="TechTriage", page_icon="🛠️", layout="centered")

nav = st.navigation([
    st.Page("views/triage.py", title="TechTriage", icon="🛠️", default=True),
    st.Page("views/study_timer.py", title="Study timer", icon="⏱️"),
])
nav.run()
