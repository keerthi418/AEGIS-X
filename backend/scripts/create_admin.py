from getpass import getpass

from app.database.connection import Base, engine, SessionLocal
from app.database import models
from app.database.models import User
from app.core.security import hash_password


def create_admin():

    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    try:

        print("\n===== AEGIS-X ADMIN SETUP =====")

        username = input("Enter admin username: ").strip()
        email = input("Enter admin email: ").strip()
        password = getpass("Enter admin password: ")

        if len(username) < 3:
            print("Username must contain at least 3 characters.")
            return

        if len(password) < 8:
            print("Password must contain at least 8 characters.")
            return

        existing = db.query(User).filter(
            (User.username == username) |
            (User.email == email)
        ).first()

        if existing:
            print("Username or email already exists.")
            return

        admin = User(
            username=username,
            email=email,
            hashed_password=hash_password(password),
            role="admin",
            is_active=True
        )

        db.add(admin)
        db.commit()

        print("\nAdmin account created successfully!")

    finally:
        db.close()


if __name__ == "__main__":
    create_admin()