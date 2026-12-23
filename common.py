"""Things every page needs: the side menu, the data files, and the seat rules."""

import pandas as pd
import streamlit as st

from design import banner, load_look
from texts import TEXT

DATA_FILE = "data/registrations.csv"
WORKSHOP_FILE = "data/workshops.csv"

# The two values used in the "status" column of the registrations file.
REGISTERED = "registered"
WAITING = "waiting"

# ---------- The page ----------


def start_page(title, subtitle):
    """Draw the top menu and the banner. Return (words, is_arabic).

    title and subtitle are names from texts.py, such as "dashboard_title".
    """
    language = st.session_state.get("language", "العربية")
    other_language = "English" if language == "العربية" else "العربية"
    words = TEXT[language]
    is_arabic = language == "العربية"
    load_look(is_arabic)

    with st.container(horizontal=True, vertical_alignment="center", key="menu"):
        st.page_link("app.py", label=words["nav_home"], icon=":material/edit_note:")
        st.page_link(
            "pages/1_Dashboard.py",
            label=words["nav_dashboard"],
            icon=":material/bar_chart:",
        )
        st.page_link(
            "pages/3_Attendance.py",
            label=words["nav_attendance"],
            icon=":material/how_to_reg:",
        )
        st.page_link(
            "pages/2_Cancel.py",
            label=words["nav_cancel"],
            icon=":material/event_busy:",
        )
        if st.button(other_language, icon=":material/language:", key="language_button"):
            # Remember the choice so it survives moving to another page.
            st.session_state["language"] = other_language
            st.rerun()

    banner(words[title], words[subtitle], words["credit"])
    return words, is_arabic


# ---------- The data files ----------


def read_table(file, needed_columns, words):
    """Read a CSV file. If it cannot be read, show a message, not a crash."""
    try:
        # dtype=str and keep_default_na=False keep every value exactly as typed.
        table = pd.read_csv(
            file, dtype=str, keep_default_na=False, encoding="utf-8-sig"
        )
        if set(needed_columns).issubset(table.columns):
            return table
    except (OSError, ValueError):
        pass
    st.error(words["file_missing"].format(file=file))
    st.stop()


def read_registrations(words):
    columns = ["timestamp", "full_name", "email", "workshop", "department"]
    table = read_table(DATA_FILE, columns, words)
    # Files made before Week 13 do not have these two columns yet.
    if "status" not in table.columns:
        table["status"] = REGISTERED
    if "attended" not in table.columns:
        table["attended"] = ""
    return table


def read_workshops(words):
    columns = ["workshop_name", "workshop_date", "capacity"]
    return read_table(WORKSHOP_FILE, columns, words)


def to_csv_bytes(table):
    """Turn a table into CSV. utf-8-sig lets Excel show Arabic correctly."""
    return table.to_csv(index=False).encode("utf-8-sig")


def save_registrations(table, words):
    """Write the whole table to the file. Return True if it worked."""
    try:
        with open(DATA_FILE, "wb") as file:
            file.write(to_csv_bytes(table))
        return True
    except PermissionError:
        st.error(words["file_locked"])
        return False


# ---------- The seat rules ----------


def seats_left(registrations, workshops, workshop):
    """Free seats in one workshop, or None if it has no limit."""
    row = workshops[workshops["workshop_name"] == workshop]
    if row.empty:
        return None
    capacity = pd.to_numeric(row["capacity"].iloc[0], errors="coerce")
    if pd.isna(capacity):
        return None
    taken = (registrations["workshop"] == workshop) & (
        registrations["status"] == REGISTERED
    )
    return max(int(capacity) - int(taken.sum()), 0)


def give_free_seats(registrations, workshops, workshop):
    """Move people from the waiting list into free seats, first come first served.

    Returns the new table and the row numbers of the people who got a seat.
    """
    table = registrations.copy()
    waiting = table[(table["workshop"] == workshop) & (table["status"] == WAITING)]
    free = seats_left(table, workshops, workshop)
    # Rows are saved in order of arrival, so the first rows waited longest.
    lucky = waiting.index if free is None else waiting.index[:free]
    table.loc[lucky, "status"] = REGISTERED
    return table, list(lucky)


# ---------- Showing data ----------


def workshop_labels(workshops, is_arabic):
    """Match each workshop's saved (English) name to the name shown on screen."""
    names = workshops["workshop_name"]
    if is_arabic and "workshop_name_ar" in workshops.columns:
        # Fall back to the English name where no Arabic name was written.
        shown = workshops["workshop_name_ar"].where(
            workshops["workshop_name_ar"] != "", names
        )
    else:
        shown = names
    return dict(zip(names, shown))


def for_display(table, labels, words):
    """A copy of the table with headings and values in the chosen language."""
    shown = table.copy()
    shown["workshop"] = shown["workshop"].replace(labels)
    shown["status"] = shown["status"].replace(
        {REGISTERED: words["registered"], WAITING: words["waiting"]}
    )
    shown["attended"] = shown["attended"].replace({"yes": words["yes"]})
    return shown.rename(columns=words)
