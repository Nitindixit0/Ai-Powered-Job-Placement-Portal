
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_role
from app.core.roles import UserRole
from app.models.user import User
from app.schemas.application import (
    ApplicationCreate,
    ApplicationResponse,
    ApplicationStatusUpdate,
)
from app.services.application_service import (
    apply_for_job,
    get_student_applications,
    get_job_applications,
    update_application_status,
)
from app.services.company_service import get_company_by_recruiter
from app.services.job_service import get_job_by_id

router = APIRouter(prefix="/applications", tags=["Applications"])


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
    response_model=ApplicationResponse,
    status_code=status.HTTP_201_CREATED,
)
def submit_application(
    application_data: ApplicationCreate,
    db: Session = Depends(get_db),
    student: User = Depends(require_role(UserRole.STUDENT)),
):
    try:
        return apply_for_job(db, student, application_data)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )


@router.get("/my", response_model=list[ApplicationResponse])
def my_applications(
    db: Session = Depends(get_db),
    student: User = Depends(require_role(UserRole.STUDENT)),
):
    return get_student_applications(db, student.id)


@router.get(
    "/job/{job_id}",
    response_model=list[ApplicationResponse],
)
def applications_for_job(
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
            detail="You cannot view applications for another company's job.",
        )

    return get_job_applications(db, job_id)


@router.patch(
    "/{application_id}/status",
    response_model=ApplicationResponse,
)
def change_application_status(
    application_id: int,
    status_data: ApplicationStatusUpdate,
    db: Session = Depends(get_db),
    recruiter: User = Depends(get_approved_recruiter),
):
    from app.models.application import Application

    application = (
        db.query(Application)
        .filter(Application.id == application_id)
        .first()
    )

    if not application:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found.",
        )

    job = get_job_by_id(db, application.job_id)
    company = get_company_by_recruiter(db, recruiter.id)

    if not job or not company or job.company_id != company.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You cannot update this application.",
        )

    return update_application_status(
        db,
        application,
        status_data.status,
    )
