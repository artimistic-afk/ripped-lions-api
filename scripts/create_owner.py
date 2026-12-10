"""Create the first owner account. Run once, with the database running:
python scripts/create_owner.py
"""

import sys
from getpass import getpass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from pydantic import ValidationError  # noqa: E402

from config.database import SessionLocal  # noqa: E402
from users import services  # noqa: E402
from users.serializers import UserCreate  # noqa: E402


def main() -> None:
    username = input("Username (small letters, e.g. abdurrahman): ").strip().lower()
    full_name = input("Full name: ").strip()
    password = getpass("Password (at least 8 characters, hidden while typing): ")
    if getpass("Password again: ") != password:
        sys.exit("The two passwords are different. Nothing was saved.")
    try:
        data = UserCreate(
            username=username, full_name=full_name, password=password, role="owner"
        )
    except ValidationError as error:
        sys.exit(f"Not saved:\n{error}")
    with SessionLocal() as db:
        if services.get_by_username(db, username):
            sys.exit(f"'{username}' already exists. Nothing was saved.")
        services.create_user(db, data)
    print(f"Owner '{username}' created. Log in at /docs with the Authorize button.")


if __name__ == "__main__":
    main()