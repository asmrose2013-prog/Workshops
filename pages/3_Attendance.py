"""Workshop Registration Desk - staff tick who attended each workshop."""

import streamlit as st

from common import (
    REGISTERED,
    read_registrations,
    read_workshops,
    save_registrations,
    start_page,
    workshop_labels,
)

st.set_page_config(page_title="Attendance", page_icon="✅", layout="wide")
words, is_arabic = start_page("attendance_title", "attendance_help")

registrations = read_registrations(words)
workshops = read_workshops(words)
labels = workshop_labels(workshops, is_arabic)

workshop = st.selectbox(
    words["workshop"], workshops["workshop_name"], format_func=labels.get
)

# Only people with a seat. The waiting list did not attend.
people = registrations[
    (registrations["workshop"] == workshop) & (registrations["status"] == REGISTERED)
]
if people.empty:
    st.info(words["attendance_none"])
    st.stop()

# One tick box for each person, already ticked if they were marked before.
ticks = {}
with st.form("attendance_form"):
    for row_number, person in people.iterrows():
        ticks[row_number] = st.checkbox(
            f"{person['full_name']} - {person['department']}",
            value=person["attended"] == "yes",
            key=f"attended_{person['timestamp']}_{person['email']}_{workshop}",
        )
    saved = st.form_submit_button(words["save"], type="primary")

if saved:
    for row_number, came in ticks.items():
        registrations.loc[row_number, "attended"] = "yes" if came else ""
    if save_registrations(registrations, words):
        came_count = sum(ticks.values())
        st.success(words["attendance_saved"].format(n=came_count, total=len(ticks)))
