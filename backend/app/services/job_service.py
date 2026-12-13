"""Removal job orchestration: create, execute, track."""
from __future__ import annotations

import json
from datetime import datetime
from typing import List, Optional

from sqlalchemy.orm import Session

from app.models import Broker, JobStatus, Profile, RemovalJob
from app.services import broker_service, profile_service
from app.services.adapter import OptOutRequest


def create_job(
    db: Session,
    user_id: str,
    profile_id: str,
    broker_ids: List[str],
) -> List[RemovalJob]:
    jobs = []
    for bid in broker_ids:
        job = RemovalJob(user_id=user_id, profile_id=profile_id, broker_id=bid)
        db.add(job)
        jobs.append(job)
    db.commit()
    for j in jobs:
        db.refresh(j)
    return jobs


def list_jobs(db: Session, user_id: str, status: Optional[str] = None) -> List[RemovalJob]:
    q = db.query(RemovalJob).filter(RemovalJob.user_id == user_id)
    if status:
        q = q.filter(RemovalJob.status == status)
    return q.order_by(RemovalJob.created_at.desc()).all()


def get_job(db: Session, job_id: str, user_id: str) -> Optional[RemovalJob]:
    return db.query(RemovalJob).filter(RemovalJob.id == job_id, RemovalJob.user_id == user_id).first()


def execute_job(db: Session, job: RemovalJob) -> RemovalJob:
    """Run a single removal job using the broker's adapter."""
    job.status = JobStatus.RUNNING
    job.attempts += 1
    db.commit()

    profile = db.query(Profile).filter(Profile.id == job.profile_id).first()
    broker = db.query(Broker).filter(Broker.id == job.broker_id).first()
    if not profile or not broker:
        job.status = JobStatus.FAILED
        job.last_error = "Profile or broker missing"
        db.commit()
        return job

    pii = profile_service.decrypt_pii_blob(profile.pii_encrypted)
    request = OptOutRequest(
        full_name=pii.get("full_name", ""),
        email=pii.get("email"),
        phones=pii.get("phones", []),
        addresses=pii.get("addresses", []),
        date_of_birth=pii.get("date_of_birth"),
        ssn_last4=pii.get("ssn_last4"),
    )

    # Load adapter from broker's YAML config
    if broker.adapter_path:
        try:
            config = broker_service.load_adapter_yaml(broker.adapter_path)
        except Exception as exc:
            job.status = JobStatus.FAILED
            job.last_error = f"Failed to load adapter config: {exc}"
            db.commit()
            return job
    else:
        job.status = JobStatus.NEEDS_MANUAL
        job.result_summary = f"Manual opt-out required: {broker.website or broker.opt_out_url or 'no URL'}"
        job.completed_at = datetime.utcnow()
        db.commit()
        return job

    from app.services.adapter import load_adapter

    adapter = load_adapter(config)
    try:
        result = adapter.request_removal(request)
        job.status = {
            "completed": JobStatus.COMPLETED,
            "failed": JobStatus.FAILED,
            "needs_manual": JobStatus.NEEDS_MANUAL,
        }.get(result.status, JobStatus.FAILED)
        job.result_summary = result.message
        if result.status == "failed":
            job.last_error = result.message
        if job.status in (JobStatus.COMPLETED, JobStatus.FAILED, JobStatus.NEEDS_MANUAL):
            job.completed_at = datetime.utcnow()
    except Exception as exc:
        job.status = JobStatus.FAILED
        job.last_error = str(exc)
        job.completed_at = datetime.utcnow()

    db.commit()
    db.refresh(job)
    return job


def pending_jobs(db: Session, limit: int = 10) -> List[RemovalJob]:
    return (
        db.query(RemovalJob)
        .filter(RemovalJob.status == JobStatus.PENDING)
        .order_by(RemovalJob.created_at.asc())
        .limit(limit)
        .all()
    )