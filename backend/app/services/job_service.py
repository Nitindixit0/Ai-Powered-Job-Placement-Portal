
from sqlalchemy.orm import Session

from app.models.company import Company
from app.models.job import Job
from app.schemas.job import JobCreate, JobUpdate


def create_job(
    db: Session,
    company: Company,
    job_data: JobCreate,
) -> Job:
    job = Job(
        company_id=company.id,
        **job_data.model_dump(),
    )

    db.add(job)
    db.commit()
    db.refresh(job)

    return job


def get_job_by_id(
    db: Session,
    job_id: int,
) -> Job | None:
    return db.query(Job).filter(Job.id == job_id).first()


def get_all_active_jobs(
    db: Session,
    skip: int = 0,
    limit: int = 10,
    location: str | None = None,
    job_type: str | None = None,
    search: str | None = None,
) -> list[Job]:
    query = db.query(Job).filter(Job.is_active.is_(True))

    if location:
        query = query.filter(Job.location.ilike(f"%{location}%"))

    if job_type:
        query = query.filter(Job.job_type.ilike(f"%{job_type}%"))

    if search:
        query = query.filter(
            Job.title.ilike(f"%{search}%")
            | Job.description.ilike(f"%{search}%")
        )

    return (
        query.order_by(Job.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


def update_job(
    db: Session,
    job: Job,
    job_data: JobUpdate,
) -> Job:
    update_data = job_data.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(job, field, value)

    db.commit()
    db.refresh(job)

    return job


def delete_job(db: Session, job: Job) -> None:
    db.delete(job)
    db.commit()
