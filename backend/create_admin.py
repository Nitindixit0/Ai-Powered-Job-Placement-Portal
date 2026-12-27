from getpass import getpass

from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.core.roles import UserRole
from app.core.security import hash_password
from app.models.user import User


def create_admin():
    db: Session = SessionLocal()

    try:
        full_name = input("Enter admin name: ").strip()
        email = input("Enter admin email: ").strip().lower()
        password = getpass("Enter admin password: ")

        if len(full_name) < 2:
            print("Name must contain at least 2 characters.")
            return

        if len(password) < 8:
            print("Password must contain at least 8 characters.")
            return

        existing_user = (
            db.query(User)
            .filter(User.email == email)
            .first()
        )

        if existing_user:
            print("This email is already registered.")
            return

        admin = User(
            full_name=full_name,
            email=email,
            hashed_password=hash_password(password),
            role=UserRole.ADMIN.value,
            is_active=True,
            is_approved=True,
        )

        db.add(admin)
        db.commit()
        db.refresh(admin)

        print("\nAdmin account created successfully!")
        print(f"Admin ID: {admin.id}")
        print(f"Admin Email: {admin.email}")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    create_admin()