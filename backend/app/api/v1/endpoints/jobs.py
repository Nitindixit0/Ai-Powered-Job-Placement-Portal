
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_role
from app.core.roles import UserRole
from app.models.user import User
from app.schemas.job import JobCreate, JobUpdate, JobResponse
from app.services.company_service import get_company_by_recruiter
from app.services.job_service import (
    create_job,
    get_job_by_id,
    get_all_active_jobs,
    update_job,
    delete_job,
)

router = APIRouter(prefix="/jobs", tags=["Jobs"])


def get_approved_recruiter(
    current_user: User = Depends(require_role(UserRole.RECRUITER)),
) -> User:
    if not current_user.is_approved:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Your recruiter account is awaiting approval.",
        )
    return current_user


@router.post(
    "/",
    response_model=JobResponse,
    status_code=status.HTTP_201_CREATED,
)
def post_job(
    job_data: JobCreate,
    db: Session = Depends(get_db),
    recruiter: User = Depends(get_approved_recruiter),
):
    company = get_company_by_recruiter(db, recruiter.id)

    if not company:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Please register your company profile first.",
        )

    if (
        job_data.salary_min is not None
        and job_data.salary_max is not None
        and job_data.salary_min > job_data.salary_max
    ):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Minimum salary cannot exceed maximum salary.",
        )

    return create_job(db, company, job_data)


@router.get("/", response_model=list[JobResponse])
def list_jobs(
    db: Session = Depends(get_db),
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=10, ge=1, le=100),
    location: str | None = None,
    job_type: str | None = None,
    search: str | None = None,
):
    return get_all_active_jobs(
        db=db,
        skip=skip,
        limit=limit,
        location=location,
        job_type=job_type,
        search=search,
    )


@router.get("/{job_id}", response_model=JobResponse)
def job_details(
    job_id: int,
    db: Session = Depends(get_db),
):
    job = get_job_by_id(db, job_id)

    if not job or not job.is_active:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found.",
        )

    return job


@router.put("/{job_id}", response_model=JobResponse)
def edit_job(
    job_id: int,
    job_data: JobUpdate,
    db: Session = Depends(get_db),
    recruiter: User = Depends(get_approved_recruiter),
):
    job = get_job_by_id(db, job_id)

    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found.",
        )

    company = get_company_by_recruiter(db, recruiter.id)

    if not company or job.company_id != company.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot update another company's job.",
        )

    update_data = job_data.model_dump(exclude_unset=True)

    salary_min = update_data.get("salary_min", job.salary_min)
    salary_max = update_data.get("salary_max", job.salary_max)

    if (
        salary_min is not None
        and salary_max is not None
        and salary_min > salary_max
    ):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Minimum salary cannot exceed maximum salary.",
        )

    return update_job(db, job, job_data)


@router.delete("/{job_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_job(
    job_id: int,
    db: Session = Depends(get_db),
    recruiter: User = Depends(get_approved_recruiter),
):
    job = get_job_by_id(db, job_id)

    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Job not found.",
        )

    company = get_company_by_recruiter(db, recruiter.id)

    if not company or job.company_id != company.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot delete another company's job.",
        )

    delete_job(db, job)
    return None
