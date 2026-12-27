
from sqlalchemy.orm import Session

from app.models.application import Application
from app.models.job import Job
from app.models.user import User
from app.schemas.application import ApplicationCreate


def apply_for_job(
    db: Session,
    student: User,
    application_data: ApplicationCreate,
) -> Application:
    job = (
        db.query(Job)
        .filter(
            Job.id == application_data.job_id,
            Job.is_active.is_(True),
        )
        .first()
    )

    if not job:
        raise ValueError("Job not found or no longer active.")

    existing_application = (
        db.query(Application)
        .filter(
            Application.student_id == student.id,
            Application.job_id == job.id,
        )
        .first()
    )

    if existing_application:
        raise ValueError("You have already applied for this job.")

    application = Application(
        student_id=student.id,
        job_id=job.id,
        cover_letter=application_data.cover_letter,
        resume_url=application_data.resume_url,
    )

    db.add(application)
    db.commit()
    db.refresh(application)

    return application


def get_student_applications(
    db: Session,
    student_id: int,
) -> list[Application]:
    return (
        db.query(Application)
        .filter(Application.student_id == student_id)
        .order_by(Application.applied_at.desc())
        .all()
    )


def get_job_applications(
    db: Session,
    job_id: int,
) -> list[Application]:
    return (
        db.query(Application)
        .filter(Application.job_id == job_id)
        .order_by(Application.applied_at.desc())
        .all()
    )


def update_application_status(
    db: Session,
    application: Application,
    status: str,
) -> Application:
    application.status = status

    db.commit()
    db.refresh(application)

    return application
