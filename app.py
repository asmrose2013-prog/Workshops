"""Workshop Registration Desk - main page: the form and the registrations table."""

from datetime import datetime

import pandas as pd
import streamlit as st

from common import (
    REGISTERED,
    WAITING,
    for_display,
    give_free_seats,
    read_registrations,
    read_workshops,
    save_registrations,
    seats_left,
    start_page,
    to_csv_bytes,
    workshop_labels,
)
from design import date_parts, show_table, workshop_cards

st.set_page_config(page_title="Workshop Desk", page_icon="📝", layout="wide")
words, is_arabic = start_page("title", "subtitle")

registrations = read_registrations(words)
workshops = read_workshops(words)
labels = workshop_labels(workshops, is_arabic)
dates = dict(zip(workshops["workshop_name"], workshops["workshop_date"]))


def describe(workshop):
    """What the dropdown shows: name, date, and seats left."""
    free = seats_left(registrations, workshops, workshop)
    day, month = date_parts(dates[workshop], words)
    text = f"{labels[workshop]} ({day} {month})"
    if free is None:
        return text
    if free == 0:
        return f"{text} - {words['full']}"
    return f"{text} - {words['seats'].format(n=free)}"


# ---------- 1. The workshops and the form ----------

st.subheader(words["workshops"])
free_seats = {
    name: seats_left(registrations, workshops, name)
    for name in workshops["workshop_name"]
}
workshop_cards(workshops, labels, free_seats, words)

st.subheader(words["new_registration"])

# The number in each key goes up after a successful registration. New keys mean
# new, empty boxes. After a refusal it stays the same, so nothing typed is lost.
form_number = st.session_state.get("form_number", 0)

with st.form("registration_form"):
    # Two rows of two boxes. On a phone they stack in this same order.
    left, right = st.columns(2)
    left_below, right_below = st.columns(2)
    full_name = left.text_input(words["full_name"], key=f"name_{form_number}")
    email = right.text_input(words["email"], key=f"email_{form_number}")
    workshop = left_below.selectbox(
        words["workshop"],
        workshops["workshop_name"],
        format_func=describe,
        key=f"workshop_{form_number}",
    )
    department = right_below.text_input(
        words["department"], key=f"department_{form_number}"
    )
    submitted = st.form_submit_button(words["register"], type="primary")

# ---------- 2. Check, then save ----------

if submitted:
    full_name = full_name.strip()
    email = email.strip().lower()
    department = department.strip()

    problems = []
    if full_name == "":
        problems.append(words["need_name"])
    if "@" not in email:
        problems.append(words["need_email"])
    if department == "":
        problems.append(words["need_department"])

    # Same email AND same workshop. A different workshop is allowed.
    same_email = registrations["email"].str.strip().str.lower() == email
    same_workshop = registrations["workshop"] == workshop
    earlier = registrations[same_email & same_workshop]
    if not earlier.empty:
        if earlier["status"].iloc[0] == WAITING:
            problems.append(words["duplicate_waiting"])
        else:
            problems.append(words["duplicate"])

    if problems:
        for problem in problems:
            st.error(problem)
    else:
        # Everyone joins the end of the queue, then free seats are given out.
        # If there is a free seat, this person gets it straight away.
        new_row = {
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "full_name": full_name,
            "email": email,
            "workshop": workshop,
            "department": department,
            "status": WAITING,
            "attended": "",
        }
        updated = pd.concat(
            [registrations, pd.DataFrame([new_row])], ignore_index=True
        ).fillna("")
        updated, _ = give_free_seats(updated, workshops, workshop)

        if save_registrations(updated, words):
            got_seat = updated["status"].iloc[-1] == REGISTERED
            queue = updated[
                (updated["workshop"] == workshop) & (updated["status"] == WAITING)
            ]
            st.session_state["just_saved"] = {
                "name": full_name,
                "workshop": workshop,
                "place": 0 if got_seat else len(queue),
            }
            st.session_state["form_number"] = form_number + 1
            st.rerun()

if "just_saved" in st.session_state:
    saved = st.session_state.pop("just_saved")
    shown_name = labels.get(saved["workshop"], saved["workshop"])
    if saved["place"] == 0:
        st.success(words["saved"].format(name=saved["name"], workshop=shown_name))
    else:
        st.warning(
            words["waiting_saved"].format(
                name=saved["name"], workshop=shown_name, place=saved["place"]
            )
        )

# ---------- 3. Search, tables and download ----------

st.subheader(words["registrations"])

if registrations.empty:
    st.info(words["none_yet"])
    st.stop()

search = st.text_input(words["search"]).strip()
# case=False ignores capitals. regex=False treats . and + as plain text.
in_name = registrations["full_name"].str.contains(search, case=False, regex=False)
in_email = registrations["email"].str.contains(search, case=False, regex=False)
found = in_name | in_email

is_waiting = registrations["status"] == WAITING
tab_registered, tab_waiting = st.tabs(
    [
        words["tab_registered"].format(n=int((~is_waiting & found).sum())),
        words["tab_waiting"].format(n=int((is_waiting & found).sum())),
    ]
)


def show_list(group, total_text, empty_text):
    """Show one list: a line with the count, then the table, newest first."""
    everyone = registrations[group]
    matches = registrations[group & found]
    if everyone.empty:
        st.info(empty_text)
        return
    if search:
        st.write(words["found"].format(found=len(matches), n=len(everyone)))
    else:
        st.write(total_text.format(n=len(everyone)))
    if matches.empty:
        st.info(words["no_match"])
    else:
        # The tab already says who is waiting, so the status column is not needed.
        table = for_display(matches[::-1], labels, words)
        show_table(table.drop(columns=[words["status"]]))


with tab_registered:
    show_list(~is_waiting, words["total"], words["none_yet"])
with tab_waiting:
    show_list(is_waiting, words["total_waiting"], words["none_waiting"])

st.download_button(
    words["download"],
    data=to_csv_bytes(registrations),
    file_name="registrations.csv",
    mime="text/csv",
    icon=":material/download:",
)
