from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class JobCreate(BaseModel):
    title: str = Field(min_length=2, max_length=150)
    description: str = Field(min_length=20)
    requirements: Optional[str] = None
    location: str = Field(min_length=2, max_length=150)
    job_type: str = Field(min_length=2, max_length=50)
    salary_min: Optional[int] = Field(default=None, ge=0)
    salary_max: Optional[int] = Field(default=None, ge=0)
    application_deadline: Optional[datetime] = None


class JobUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=2, max_length=150)
    description: Optional[str] = Field(default=None, min_length=20)
    requirements: Optional[str] = None
    location: Optional[str] = Field(default=None, min_length=2, max_length=150)
    job_type: Optional[str] = Field(default=None, min_length=2, max_length=50)
    salary_min: Optional[int] = Field(default=None, ge=0)
    salary_max: Optional[int] = Field(default=None, ge=0)
    application_deadline: Optional[datetime] = None
    is_active: Optional[bool] = None


class JobResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    company_id: int
    title: str
    description: str
    requirements: Optional[str] = None
    location: str
    job_type: str
    salary_min: Optional[int] = None
    salary_max: Optional[int] = None
    application_deadline: Optional[datetime] = None
    is_active: bool
    created_at: datetime