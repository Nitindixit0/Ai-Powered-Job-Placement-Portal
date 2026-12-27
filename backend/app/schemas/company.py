from pydantic import BaseModel, ConfigDict, Field, HttpUrl
from typing import Optional
from datetime import datetime


class CompanyCreate(BaseModel):
    company_name: str = Field(min_length=2, max_length=150)
    website: Optional[HttpUrl] = None
    industry: Optional[str] = Field(default=None, max_length=100)
    description: Optional[str] = None
    location: Optional[str] = Field(default=None, max_length=150)


class CompanyUpdate(BaseModel):
    company_name: Optional[str] = Field(default=None, min_length=2, max_length=150)
    website: Optional[HttpUrl] = None
    industry: Optional[str] = Field(default=None, max_length=100)
    description: Optional[str] = None
    location: Optional[str] = Field(default=None, max_length=150)


class CompanyResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    recruiter_id: int
    company_name: str
    website: Optional[HttpUrl] = None
    industry: Optional[str] = None
    description: Optional[str] = None
    location: Optional[str] = None
    created_at: datetime