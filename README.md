# Job Application Tracker

A small full-stack web app to keep track of job and internship applications.

- **Backend:** Python, Flask, SQLite (REST API)
- **Frontend:** plain HTML, CSS and JavaScript (no build step)

## Features

- Add an application with company, role, status, date and notes
- Change the status from a dropdown (Wishlist, Applied, Interview, Offer, Rejected)
- Filter by status, delete entries
- Summary counts at the top
- Unit tests for the API

## Run it

```bash
pip install -r requirements.txt
python app.py
```

Open http://127.0.0.1:5000

## Run the tests

```bash
python -m unittest
```

## API

| Method | Path | Description |
|--------|------|-------------|
| GET | `/api/applications?status=Applied` | List applications (filter optional) |
| POST | `/api/applications` | Create (`company`, `role` required) |
| PUT | `/api/applications/<id>` | Update any fields |
| DELETE | `/api/applications/<id>` | Delete |
| GET | `/api/stats` | Counts per status |

## Project layout

```
app.py          Flask app, database setup, API routes
test_app.py     API tests
static/         index.html, style.css, app.js
```

## Ideas to extend

- Login so several users can have their own list
- Follow-up reminders by date
- Switch SQLite to PostgreSQL
