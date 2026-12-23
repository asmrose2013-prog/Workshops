"""How the app looks. The colours and sizes are in static/style.css."""

from html import escape
from pathlib import Path

import pandas as pd
import streamlit as st

STATIC = Path(__file__).parent / "static"


def load_look(is_arabic):
    """Add our styles to the page, plus right-to-left rules for Arabic."""
    css = (STATIC / "style.css").read_text(encoding="utf-8")
    if is_arabic:
        css += (STATIC / "arabic.css").read_text(encoding="utf-8")
    st.html(f"<style>{css}</style>")


# escape() below makes sure that text from the data files is shown as plain
# text, and can never be run by the browser as code.


def banner(title, subtitle, credit):
    """The green block at the top of every page."""
    st.html(
        f"""<div class="banner"><h1>{escape(title)}</h1>
        <p>{escape(subtitle)}</p><small>{escape(credit)}</small></div>"""
    )


def date_parts(text, words):
    """Turn "2026-10-05" into ("5", "October"). Leave other text as it is."""
    date = pd.to_datetime(text, errors="coerce")
    if pd.isna(date):
        return "", text
    return str(date.day), words["months"][date.month - 1]


def workshop_cards(workshops, labels, free_seats, words):
    """One card for each workshop: its date, its name and how full it is."""
    cards = ""
    for _, row in workshops.iterrows():
        name = row["workshop_name"]
        day, month = date_parts(row["workshop_date"], words)
        free = free_seats[name]

        seats = ""
        if free is not None:
            capacity = int(float(row["capacity"]))
            taken = capacity - free
            percent = 100 * taken / capacity if capacity else 100
            note = words["seats_taken"].format(taken=taken, capacity=capacity)
            if free == 0:
                note = words["full"]
            seats = f"""<div class="bar"><i style="width:{percent:.0f}%"></i></div>
            <span class="seats">{escape(note)}</span>"""

        cards += f"""<div class="card {'full' if free == 0 else ''}">
        <div class="date"><b>{escape(day)}</b> {escape(month)}</div>
        <div class="name">{escape(labels[name])}</div>{seats}</div>"""
    st.html(f'<div class="cards">{cards}</div>')


def show_table(table):
    """Show a table in our own style. pandas escapes the text for us."""
    html = table.to_html(index=False, border=0, classes="desk-table", escape=True)
    st.html(f'<div class="table-box">{html}</div>')
