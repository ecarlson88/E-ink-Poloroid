"""Set a new upload password on the magnet server.

Run it on the server, as root: it asks for the password (hidden), replaces
UPLOAD_PASSWORD_HASH in the .env file and restarts the app. The previous .env is kept
as .env.bak. Photos and paired magnets are not touched. Standard library only.
"""
import argparse
import getpass
import hashlib
import os
import shutil
import subprocess
from pathlib import Path

KEY = "UPLOAD_PASSWORD_HASH="


def hash_password(password: str) -> str:
    """Same format as hash_password in server/app.py."""
    salt = os.urandom(16)
    digest = hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1)
    return f"scrypt${salt.hex()}${digest.hex()}"


def set_hash(env: Path, hashed: str) -> None:
    line = KEY + hashed.replace("$", "$$")   # docker compose reads $$ as one $
    lines = env.read_text(encoding="utf-8").splitlines()
    kept = [x for x in lines if not x.startswith(KEY)]
    at = next((i for i, x in enumerate(lines) if x.startswith(KEY)), len(kept))
    kept.insert(at, line)
    backup = env.with_name(env.name + ".bak")
    shutil.copy2(env, backup)
    os.chmod(backup, 0o600)
    env.write_text("\n".join(kept) + "\n", encoding="utf-8")


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--dir", type=Path, default=Path("/opt/magnet"), help="folder with .env and docker-compose.yml")
    args = p.parse_args()
    first = getpass.getpass("New upload password: ")
    if not first:
        raise SystemExit("Empty password: nothing changed.")
    if getpass.getpass("Again: ") != first:
        raise SystemExit("They do not match: nothing changed.")
    set_hash(args.dir / ".env", hash_password(first))
    subprocess.run(["docker", "compose", "up", "-d"], cwd=args.dir, check=True)
    print("Done: log in with the new password.")


if __name__ == "__main__":
    main()
