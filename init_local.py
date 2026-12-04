"""Create local signing keys once, before running Django."""
import os
from pathlib import Path
import secrets

base_dir = Path(__file__).resolve().parent
for filename, label in [(".local-key", "Local key"), (".receipt-key", "Receipt key")]:
    path = base_dir / filename
    try:
        fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
    except FileExistsError:
        print(f"{label} already exists.")
    else:
        with os.fdopen(fd, "w") as file:
            file.write(secrets.token_urlsafe(50))
        print(f"{label} created.")
