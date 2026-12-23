# Workshop Registration Desk

## What it does

A web app for registering people for workshops. Visitors fill in a form, staff
search the registrations, and a dashboard shows how many people signed up for
each workshop. Everything can be shown in Arabic or English.

Added in Week 13:

- Download all registrations as a CSV file
- Workshop capacity, taken from `data/workshops.csv`
- A waiting list when a workshop is full
- Cancel a registration by email. The next person waiting gets the seat
- Attendance marking, saved back to the file
- Arabic and English labels

## How to run it

```
pip install -r requirements.txt
streamlit run app.py
```

The browser opens at http://localhost:8501. Press Ctrl+C in the terminal to stop.

## Files

- `app.py` - the form, the checks, the search, the tables and the download
- `pages/1_Dashboard.py` - the numbers, the chart and the counts table
- `pages/2_Cancel.py` - cancel a registration
- `pages/3_Attendance.py` - mark who attended
- `common.py` - the menu, reading and saving files, and the seat rules
- `design.py` - the banner, the workshop cards and the tables
- `static/` - the colours and sizes (`style.css`, `arabic.css`) and the font
- `texts.py` - every word on the screen, in Arabic and English
- `data/workshops.csv` - the workshops. Edit this to change names, dates or capacity
- `data/registrations.csv` - where registrations are saved

The font is IBM Plex Sans Arabic, under the SIL Open Font License.

## Which parts the AI wrote

Claude (AI) wrote all the Python code, the design, the Arabic translations and this readme,
from the course's starter files, following the course's lab manual and my choice
of features.

## What does not work yet

- There is no login. Anyone who opens the app can see every name and email,
  cancel any registration and change attendance. Use made-up test data if you
  publish it.
- If you raise a capacity in `workshops.csv`, people waiting get the new seats only
  after the next registration or cancellation for that workshop.
- Workshops whose date has passed still accept registrations.
- The email check only looks for an "@" sign.
- Two people registering at the same instant could overwrite each other.
- On Streamlit Community Cloud, saved registrations are lost when the app restarts.
