from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models import JobStatus, RemovalJob, User
from app.services import job_service

router = APIRouter(prefix="/api/jobs", tags=["jobs"])


class JobCreate(BaseModel):
    profile_id: str
    broker_ids: List[str]


class JobOut(BaseModel):
    id: str
    profile_id: str
    broker_id: str
    status: str
    attempts: int
    last_error: str | None
    result_summary: str | None
    created_at: str
    completed_at: str | None

    class Config:
        from_attributes = True


@router.post("", response_model=List[JobOut], status_code=201)
def create_jobs(body: JobCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    jobs = job_service.create_job(db, user.id, body.profile_id, body.broker_ids)
    return [JobOut(id=j.id, profile_id=j.profile_id, broker_id=j.broker_id, status=j.status.value,
                   attempts=j.attempts, last_error=j.last_error, result_summary=j.result_summary,
                   created_at=str(j.created_at), completed_at=str(j.completed_at) if j.completed_at else None)
            for j in jobs]


@router.get("", response_model=List[JobOut])
def list_jobs(
    status: Optional[str] = None,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    jobs = job_service.list_jobs(db, user.id, status)
    return [JobOut(id=j.id, profile_id=j.profile_id, broker_id=j.broker_id, status=j.status.value,
                   attempts=j.attempts, last_error=j.last_error, result_summary=j.result_summary,
                   created_at=str(j.created_at), completed_at=str(j.completed_at) if j.completed_at else None)
            for j in jobs]


@router.get("/{job_id}", response_model=JobOut)
def get_job(job_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    job = job_service.get_job(db, job_id, user.id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return JobOut(id=job.id, profile_id=job.profile_id, broker_id=job.broker_id, status=job.status.value,
                  attempts=job.attempts, last_error=job.last_error, result_summary=job.result_summary,
                  created_at=str(job.created_at), completed_at=str(job.completed_at) if job.completed_at else None)