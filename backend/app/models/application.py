from sqlalchemy import (
    Column, Integer, String, DateTime,
    ForeignKey, Text, func, UniqueConstraint
)
from sqlalchemy.orm import relationship

from app.core.database import Base


class Application(Base):
    __tablename__ = "applications"

    __table_args__ = (
        UniqueConstraint(
            "student_id",
            "job_id",
            name="unique_student_job_application"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)

    student_id = Column(
        Integer,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    job_id = Column(
        Integer,
        ForeignKey("jobs.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    cover_letter = Column(Text, nullable=True)
    resume_url = Column(String(500), nullable=True)

    status = Column(
        String(30),
        default="pending",
        nullable=False
    )

    applied_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    student = relationship("User", back_populates="applications")
    job = relationship("Job", back_populates="applications")