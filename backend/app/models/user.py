from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Column,
    DateTime,
    Integer,
    String,
    func,
    text
)
from sqlalchemy.orm import relationship

from app.core.database import Base


class User(Base):
    __tablename__ = "users"

    __table_args__ = (
        CheckConstraint(
            "role IN ('student', 'recruiter', 'placement_officer', 'admin')",
            name="check_valid_user_role"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)

    full_name = Column(String(100), nullable=False)

    email = Column(String(255), unique=True, index=True, nullable=False)

    hashed_password = Column(String(255), nullable=False)

    role = Column(String(30), default="student", nullable=False)

    is_active = Column(Boolean, default=True, nullable=False)

    is_approved = Column(
        Boolean,
        default=False,
        server_default=text("false"),
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    company = relationship(
        "Company",
        back_populates="recruiter",
        uselist=False
    )

    applications = relationship(
        "Application",
        back_populates="student"
    )