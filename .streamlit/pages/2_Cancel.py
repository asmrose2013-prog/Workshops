"""Workshop Registration Desk - find a registration by email and cancel it."""

import streamlit as st

from common import (
    give_free_seats,
    read_registrations,
    read_workshops,
    save_registrations,
    start_page,
    workshop_labels,
)

st.set_page_config(page_title="Cancel a Registration", page_icon="❌", layout="wide")
words, is_arabic = start_page("cancel_title", "cancel_subtitle")

registrations = read_registrations(words)
workshops = read_workshops(words)
labels = workshop_labels(workshops, is_arabic)

# Messages from the cancellation that just happened, if there was one.
for kind, name, workshop in st.session_state.pop("cancel_messages", []):
    text = words[kind].format(name=name, workshop=labels.get(workshop, workshop))
    st.success(text)

# ---------- 1. Find ----------

email = st.text_input(words["cancel_email"]).strip().lower()
if email == "":
    st.stop()

mine = registrations[registrations["email"].str.strip().str.lower() == email]
if mine.empty:
    st.warning(words["cancel_not_found"])
    st.stop()

# ---------- 2. Choose and confirm ----------


def describe(row_number):
    row = mine.loc[row_number]
    workshop = labels.get(row["workshop"], row["workshop"])
    return f"{row['full_name']} - {workshop} ({words[row['status']]})"


chosen = st.radio(words["cancel_choose"], list(mine.index), format_func=describe)
person = mine.loc[chosen]

# The key names this exact registration, so the tick never carries over to another.
sure = st.checkbox(
    words["cancel_confirm"],
    key=f"sure_{person['timestamp']}_{email}_{person['workshop']}",
)

# ---------- 3. Cancel, then give the seat to the next person waiting ----------

if st.button(words["cancel_button"], type="primary", disabled=not sure):
    workshop = person["workshop"]
    updated = registrations.drop(index=chosen)
    updated, lucky = give_free_seats(updated, workshops, workshop)

    if save_registrations(updated, words):
        messages = [("cancelled", person["full_name"], workshop)]
        for row_number in lucky:
            name = updated.loc[row_number, "full_name"]
            messages.append(("promoted", name, workshop))
        st.session_state["cancel_messages"] = messages
        st.rerun()
