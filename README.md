# Study notes

Project for the [Cyber Security Base](https://cybersecuritybase.mooc.fi) course. It is a small Django app where you can register, log in, write private notes, search your notes and see your login history.

The app has five flaws from the **OWASP Top 10 2021** list. The fixes are in the code as comments right below each flaw (search for `FLAW` and `FIX`).

## Installation

You need Python 3.12 or newer.

macOS / Linux:
```
cd study-notes
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Windows:
```
cd study-notes
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Then open http://127.0.0.1:8000/register/ and create a user.

Use a new database when you test the flaws. If you have a `db.sqlite3` from an earlier version of this project, delete it (or move it away) and run `python manage.py migrate` again. Accounts made with an earlier version use a different password hash, and while flaw 2 is active the app only accepts its own sha256 hash, so those accounts can not log in. With the fix for flaw 2 they can log in normally.
