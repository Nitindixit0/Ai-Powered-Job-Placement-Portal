from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.dependencies import get_current_user, require_role

from app.core.database import get_db

from app.core.security import (
    hash_password,
    verify_password,
    create_access_token
)

from app.models.user import User
from app.schemas.user import UserCreate, UserLogin, UserResponse

from app.core.roles import UserRole

router = APIRouter(
    prefix="/users",
    tags=["Users"]
)


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def register_user(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):
    # Check whether the email is already registered
    existing_user = db.query(User).filter(
        User.email == user_data.email
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email is already registered"
        )

    # Hash the user's password
    hashed_password = hash_password(user_data.password)

    # Create a new user
    new_user = User(
        full_name=user_data.full_name,
        email=user_data.email,
        hashed_password=hashed_password,
        role=UserRole.STUDENT.value
    )

    # Save user in the database
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


@router.post("/login")
def login_user(
    user_data: UserLogin,
    db: Session = Depends(get_db)
):
    # Find the user by email
    user = db.query(User).filter(
        User.email == user_data.email
    ).first()

    # Check whether the user exists
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    # Verify the entered password
    if not verify_password(
        user_data.password,
        user.hashed_password
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    # Check whether the account is active
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is inactive"
        )

    # Generate JWT access token
    access_token = create_access_token(
        data={"sub": str(user.id)}
    )

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }

@router.get("/me", response_model=UserResponse)
def get_my_profile(
    current_user: User = Depends(get_current_user)
):
    return current_user

@router.get("/student/dashboard")
def student_dashboard(
    current_user: User = Depends(require_role(UserRole.STUDENT))
):
    return {
        "message": "Welcome to the Student Dashboard!",
        "user_id": current_user.id,
        "full_name": current_user.full_name,
        "role": current_user.role
    }


@router.post(
    "/recruiter/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
def register_recruiter(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):
    # Check whether the email is already registered
    existing_user = db.query(User).filter(
        User.email == user_data.email
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email is already registered"
        )

    # Hash the recruiter's password
    hashed_password = hash_password(user_data.password)

    # Create a new recruiter account
    new_recruiter = User(
        full_name=user_data.full_name,
        email=user_data.email,
        hashed_password=hashed_password,
        role=UserRole.RECRUITER.value,
        is_active=True,
        is_approved=False
    )

    # Save recruiter in the database
    db.add(new_recruiter)
    db.commit()
    db.refresh(new_recruiter)

    return new_recruiter


@router.get("/recruiter/dashboard")
def recruiter_dashboard(
    current_user: User = Depends(require_role(UserRole.RECRUITER))
):
    return {
        "message": "Welcome to the Recruiter Dashboard!",
        "user_id": current_user.id,
        "full_name": current_user.full_name,
        "role": current_user.role
    }
