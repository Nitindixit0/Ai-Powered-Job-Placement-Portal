from getpass import getpass

from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models.user import User
from app.core.roles import UserRole


def reset_recruiter_password():
    db = SessionLocal()

    try:
        email = input("Recruiter email: ").strip().lower()

        recruiter = (
            db.query(User)
            .filter(
                User.email == email,
                User.role == UserRole.RECRUITER.value
            )
            .first()
        )

        if not recruiter:
            print("Recruiter account not found.")
            return

        new_password = getpass("Enter new recruiter password: ")

        if len(new_password) < 8:
            print("Password must contain at least 8 characters.")
            return

        recruiter.hashed_password = hash_password(new_password)

        db.commit()

        print("Recruiter password reset successfully.")

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    reset_recruiter_password()