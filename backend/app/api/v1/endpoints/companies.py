
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_user, require_role
from app.core.roles import UserRole
from app.models.user import User
from app.schemas.company import CompanyCreate, CompanyUpdate, CompanyResponse
from app.services.company_service import (
    create_company,
    get_company_by_recruiter,
    update_company,
)

router = APIRouter(prefix="/companies", tags=["Companies"])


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
    response_model=CompanyResponse,
    status_code=status.HTTP_201_CREATED,
)
def register_company(
    company_data: CompanyCreate,
    db: Session = Depends(get_db),
    recruiter: User = Depends(get_approved_recruiter),
):
    try:
        return create_company(db, recruiter, company_data)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        )


@router.get("/me", response_model=CompanyResponse)
def my_company(
    db: Session = Depends(get_db),
    recruiter: User = Depends(get_approved_recruiter),
):
    company = get_company_by_recruiter(db, recruiter.id)

    if not company:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Company profile not found.",
        )

    return company


@router.put("/me", response_model=CompanyResponse)
def edit_my_company(
    company_data: CompanyUpdate,
    db: Session = Depends(get_db),
    recruiter: User = Depends(get_approved_recruiter),
):
    company = get_company_by_recruiter(db, recruiter.id)

    if not company:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Company profile not found.",
        )

    return update_company(db, company, company_data)
