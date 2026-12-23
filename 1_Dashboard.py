"""Workshop Registration Desk - dashboard page: numbers, chart and table."""

import pandas as pd
import streamlit as st

from common import (
    REGISTERED,
    WAITING,
    read_registrations,
    read_workshops,
    seats_left,
    start_page,
    workshop_labels,
)
from design import show_table

st.set_page_config(page_title="Workshop Dashboard", page_icon="📊", layout="wide")
words, is_arabic = start_page("dashboard_title", "dashboard_subtitle")

everyone = read_registrations(words)
workshops = read_workshops(words)
labels = workshop_labels(workshops, is_arabic)

if everyone.empty:
    st.info(words["none_yet"])
    st.stop()

# People on the waiting list do not have a seat, so they are counted apart.
registered = everyone[everyone["status"] == REGISTERED]
waiting = everyone[everyone["status"] == WAITING]
attended = registered[registered["attended"] == "yes"]

# ---------- 1. The latest registration ----------

# New rows are added at the end of the file, so the last row is the newest.
if not registered.empty:
    newest = registered.iloc[-1]
    when = pd.to_datetime(newest["timestamp"], errors="coerce")
    when = newest["timestamp"] if pd.isna(when) else when.strftime("%Y-%m-%d, %H:%M")
    st.caption(
        words["last"].format(
            when=when, workshop=labels.get(newest["workshop"], newest["workshop"])
        )
    )

# ---------- 2. The numbers ----------

# "Library" and " library " are the same department, so tidy before counting.
departments = registered["department"].str.strip().str.lower()

numbers = {
    "m_total": len(registered),
    "m_workshops": registered["workshop"].nunique(),
    "m_departments": departments.nunique(),
    "m_waiting": len(waiting),
    "m_attended": len(attended),
}
with st.container(key="numbers"):
    for box, (label, number) in zip(st.columns(5), numbers.items()):
        box.metric(words[label], number, border=True)

# ---------- 3. The chart and the table ----------

st.subheader(words["per_workshop"])

# value_counts puts equal workshops together and counts each group.
registered_count = registered["workshop"].value_counts()
waiting_count = waiting["workshop"].value_counts()
attended_count = attended["workshop"].value_counts()
capacity = dict(zip(workshops["workshop_name"], workshops["capacity"]))

rows = []
for name in everyone["workshop"].unique():
    free = seats_left(everyone, workshops, name)
    no_limit = free is None
    rows.append(
        {
            words["workshop"]: labels.get(name, name),
            words["count"]: int(registered_count.get(name, 0)),
            words["capacity"]: words["no_limit"] if no_limit else capacity[name],
            words["seats_left"]: words["no_limit"] if no_limit else str(free),
            words["m_waiting"]: int(waiting_count.get(name, 0)),
            words["m_attended"]: int(attended_count.get(name, 0)),
        }
    )

table = pd.DataFrame(rows).sort_values(words["count"], ascending=False)

# Settings for the chart: which column goes where, and how it looks.
# In Arabic the chart starts from the right, like the rest of the page.
chart = {
    "height": 360,
    "background": "transparent",
    "mark": {
        "type": "bar",
        "color": "#14584A",
        "cornerRadiusEnd": 6,
        "width": {"band": 0.45},
    },
    "encoding": {
        "x": {
            "field": words["workshop"],
            "type": "nominal",
            "sort": None,  # keep the table's order, biggest first
            "scale": {"reverse": is_arabic},
            # Put each word of a long workshop name on its own line.
            "axis": {
                "title": None,
                "labelAngle": 0,
                "labelExpr": "split(datum.label, ' ')",
                "labelFontSize": 12,
            },
        },
        "y": {
            "field": words["count"],
            "type": "quantitative",
            "axis": {
                "title": None,
                "tickMinStep": 1,  # people are whole numbers
                "orient": "right" if is_arabic else "left",
            },
        },
    },
}
with st.container(border=True, key="chart"):
    st.vega_lite_chart(table, chart, width="stretch")
show_table(table)
