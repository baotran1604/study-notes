# Study Notes

A small Django application for creating and searching personal study notes. It uses Python 3.13, Django, and SQLite.

## Setup

Install Python 3.13 and open the project folder.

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

Install dependencies, create local secret files, apply migrations, and start the server:

```sh
python -m pip install -r requirements.txt
python init_local.py
python manage.py migrate
python manage.py runserver
```

Open `http://127.0.0.1:8000/` and register an account. For staff access, run `python manage.py createsuperuser`.

## Security issues

Example 1 already enforces ownership. For examples 2–5, restart Django after applying a commented correction.

### 1. A01 – Broken Access Control (IDOR prevention)

The [note view](notes/views.py) requires login and looks up each note by ID and owner. Anonymous visitors are redirected to login. Other accounts receive HTTP 404 and cannot see the note in their list. The owner can read it.

Run `python manage.py test notes.tests.NotebookTests.test_private_notes` to verify these outcomes.

### 2. A02 – Cryptographic Failures

The note receipt key is regenerated on each startup, so receipts fail after a restart. Uncommenting the correction loads the dedicated persistent `.receipt-key` file instead.

[Source](config/settings.py#L22) · [Correction](config/settings.py#L23-L24) · [Before](screenshots/flaw-2-before-1.png) · [After restart](screenshots/flaw-2-before-2.png) · [After](screenshots/flaw-2-after-1.png)

### 3. A05 – Security Misconfiguration

Private pages lack a Cache-Control header. A browser may keep a local copy. Enable the commented import and all four `@never_cache` lines in [views.py](notes/views.py#L6).

Compare the same note in Chrome under Network → Headers → Response Headers. After the fix, Cache-Control includes `private` and `no-store`.

The screenshots show response headers from local Django servers. A temporary page displays the results.

[Source and fix](notes/views.py#L27-L30) · [Before](screenshots/flaw-3-before-1.png) · [After](screenshots/flaw-3-after-1.png)

HTTP results: [Before](screenshots/flaw-3-before-2.png) · [After](screenshots/flaw-3-after-2.png)

### 4. A07 – Identification and Authentication Failures

Registration rejects passwords longer than 48 characters. Uncommenting the correction raises the limit to 128 characters to support passphrases. The HTTP screenshots show a summary of registration and sign-in requests using 128-character passwords.

[Source](notes/forms.py#L16) · [Correction](notes/forms.py#L17-L18) · [Before](screenshots/flaw-4-before-1.png) · [After](screenshots/flaw-4-after-1.png)

HTTP results: [Before](screenshots/flaw-4-before-2.png) · [After](screenshots/flaw-4-after-2.png)

### 5. A09 – Security Logging and Monitoring Failures

Account activity records sign-ins but skips sign-outs. Uncommenting the correction records sign-out events in the user's history.

[Source](notes/signals.py#L23-L27) · [Correction](notes/signals.py#L24-L26) · [Before](screenshots/flaw-5-before-1.png) · [After](screenshots/flaw-5-after-1.png)
