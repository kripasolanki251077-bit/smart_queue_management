# Smart Virtual Queue Management System

A Flask + SQLite hackathon prototype with patient token generation, department queues, an admin dashboard, queue history, analytics, and QR token links.

## Requirements
- Python 3.10+
- Internet connection for the optional Google Fonts stylesheet (the app still works without it).

## Setup on Windows

Open this folder in Cursor. Open Terminal > New Terminal and run:

```powershell
py -m venv .venv
.venv\Scripts\activate
py -m pip install -r requirements.txt
py app.py
```

If `py` is not recognized, install Python from https://www.python.org/downloads/ and select **Add Python to PATH** during setup. Then use `python` instead of `py`.

Open http://127.0.0.1:5000 in your browser.

## Demo admin login
- Username: `admin`
- Password: `admin123`

Change these demo credentials before using the application outside a local demonstration. Set environment variables `ADMIN_USERNAME`, `ADMIN_PASSWORD`, and `SECRET_KEY` for a safer setup.

## Demo notes
- Queue positions and wait estimates are recalculated when a token page is loaded.
- Without JavaScript, users refresh the tracking page to see changes after admin actions.
- QR codes point to the token tracking URL. They are most useful when the app is deployed or accessed over a shared network.
- This is a hackathon prototype, not a production medical records system. Do not enter real patient medical information.
