from __future__ import annotations

import argparse

from sqlalchemy import select

from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models.enums import UserRole
from app.models.user import User


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Create a user in the database.")
    parser.add_argument("--email", default="admin@example.com")
    parser.add_argument("--password", default="Admin123!")
    parser.add_argument("--role", default="admin", choices=[role.value for role in UserRole])
    parser.add_argument("--full-name", default="Admin User")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    session = SessionLocal()
    try:
        existing = session.scalar(select(User).where(User.email == args.email))
        if existing is not None:
            print("User already exists:", existing.email)
            return

        user = User(
            email=args.email,
            full_name=args.full_name,
            hashed_password=hash_password(args.password),
            role=UserRole(args.role),
        )
        session.add(user)
        session.commit()
        session.refresh(user)
        print("Created user:", user.email, "role:", user.role.value)
    finally:
        session.close()


if __name__ == "__main__":
    main()
