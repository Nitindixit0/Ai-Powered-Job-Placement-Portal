from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class ApplicationCreate(BaseModel):
    job_id: int = Field(gt=0)
    cover_letter: Optional[str] = None
    resume_url: Optional[str] = Field(default=None, max_length=500)


class ApplicationStatusUpdate(BaseModel):
    status: str = Field(
        pattern="^(pending|reviewing|shortlisted|rejected|selected)$"
    )


class ApplicationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    student_id: int
    job_id: int
    cover_letter: Optional[str] = None
    resume_url: Optional[str] = None
    status: str
    applied_at: datetime