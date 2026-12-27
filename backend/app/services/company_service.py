
from sqlalchemy.orm import Session

from app.models.company import Company
from app.models.user import User
from app.schemas.company import CompanyCreate, CompanyUpdate


def create_company(
    db: Session,
    recruiter: User,
    company_data: CompanyCreate,
) -> Company:
    existing_company = (
        db.query(Company)
        .filter(Company.recruiter_id == recruiter.id)
        .first()
    )

    if existing_company:
        raise ValueError("You have already registered a company.")

    company = Company(
        recruiter_id=recruiter.id,
        company_name=company_data.company_name,
        website=str(company_data.website) if company_data.website else None,
        industry=company_data.industry,
        description=company_data.description,
        location=company_data.location,
    )

    db.add(company)
    db.commit()
    db.refresh(company)

    return company


def get_company_by_recruiter(
    db: Session,
    recruiter_id: int,
) -> Company | None:
    return (
        db.query(Company)
        .filter(Company.recruiter_id == recruiter_id)
        .first()
    )


def update_company(
    db: Session,
    company: Company,
    company_data: CompanyUpdate,
) -> Company:
    update_data = company_data.model_dump(exclude_unset=True)

    if "website" in update_data and update_data["website"] is not None:
        update_data["website"] = str(update_data["website"])

    for field, value in update_data.items():
        setattr(company, field, value)

    db.commit()
    db.refresh(company)

    return company
