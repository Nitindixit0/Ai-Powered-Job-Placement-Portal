
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_role
from app.core.roles import UserRole
from app.models.user import User
from app.schemas.user import UserResponse

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get(
    "/recruiters/pending",
    response_model=list[UserResponse],
)
def get_pending_recruiters(
    db: Session = Depends(get_db),
    admin: User = Depends(require_role(UserRole.ADMIN)),
):
    return (
        db.query(User)
        .filter(
            User.role == UserRole.RECRUITER.value,
            User.is_approved.is_(False),
        )
        .order_by(User.created_at.desc())
        .all()
    )


@router.patch(
    "/recruiters/{recruiter_id}/approve",
    response_model=UserResponse,
)
def approve_recruiter(
    recruiter_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_role(UserRole.ADMIN)),
):
    recruiter = (
        db.query(User)
        .filter(
            User.id == recruiter_id,
            User.role == UserRole.RECRUITER.value,
        )
        .first()
    )

    if not recruiter:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Recruiter not found.",
        )

    if recruiter.is_approved:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Recruiter is already approved.",
        )

    recruiter.is_approved = True
    db.commit()
    db.refresh(recruiter)

    return recruiter
