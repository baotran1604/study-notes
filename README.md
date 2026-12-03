# Study Notes

A small Django app for personal study notes. You can create an account, save notes and search by title. The app uses SQLite.

## Setup

Install Python 3.13. Open the project folder.

Windows (Command Prompt)

```bat
py -3.13 -m venv .venv
.venv\Scripts\activate.bat
```

Linux and macOS

```sh
python3.13 -m venv .venv
source .venv/bin/activate
```

Run these commands on all systems.

```sh
python -m pip install -r requirements.txt
python init_local.py
python manage.py migrate
python manage.py runserver
```

Open [Study Notes](http://127.0.0.1:8000/) and register. For staff access, run `python manage.py createsuperuser`.

Run tests with `python manage.py test`.

## Security issues (OWASP 2021)

The fixes are commented out in the linked files. Restart Django after each change.

### 1. [A06 – Vulnerable and Outdated Components](notes/reports.py)

The staff page lists only Django. The fix also lists installed dependencies and their versions.

[Before](screenshots/flaw-1-before-1.png) · [After fix](screenshots/flaw-1-after-1.png)

### 2. [A02 – Cryptographic Failures](config/settings.py)

[Note receipts](notes/models.py) fail verification after a restart. The fix keeps the same signing key. Save a new note to check it.

[Before](screenshots/flaw-2-before-1.png) · [After restart](screenshots/flaw-2-before-2.png) · [After fix](screenshots/flaw-2-after-1.png)

### 3. [A08 – Software and Data Integrity Failures](notes/reports.py)

Weekly Review has no checksum, so the app cannot open it. The fix adds the missing checksum.

[Before](screenshots/flaw-3-before-1.png) · [After fix](screenshots/flaw-3-after-1.png)

### 4. [A07 – Identification and Authentication Failures](notes/forms.py)

Registration rejects passwords longer than 48 characters. The fix raises the limit to 128.

[Before](screenshots/flaw-4-before-1.png) · [After fix](screenshots/flaw-4-after-1.png)

### 5. [A09 – Security Logging and Monitoring Failures](notes/signals.py)

Activity shows sign-ins but misses sign-outs. The fix records both. Uncomment both lines under Fix 5 and remove the matching `pass`.

[Before](screenshots/flaw-5-before-1.png) · [After fix](screenshots/flaw-5-after-1.png)
