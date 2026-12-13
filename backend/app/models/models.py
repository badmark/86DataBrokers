"""SQLAlchemy async-free sync models (simple, portable, self-hosted)."""
from __future__ import annotations

import enum
import uuid
from datetime import datetime

from sqlalchemy import (
    Boolean, Column, DateTime, Enum, ForeignKey, Integer, String, Text, JSON,
)
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


class JobStatus(str, enum.Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    NEEDS_MANUAL = "needs_manual"


def _uuid() -> str:
    return str(uuid.uuid4())


class User(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True, default=_uuid)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    display_name = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    profiles = relationship("Profile", back_populates="owner", cascade="all, delete-orphan")
    jobs = relationship("RemovalJob", back_populates="user", cascade="all, delete-orphan")


class Profile(Base):
    __tablename__ = "profiles"

    id = Column(String, primary_key=True, default=_uuid)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    label = Column(String, nullable=False)
    # PII stored as encrypted JSON blob (name, email, phones, addresses, dob, etc.)
    pii_encrypted = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    owner = relationship("User", back_populates="profiles")
    jobs = relationship("RemovalJob", back_populates="profile", cascade="all, delete-orphan")


class Broker(Base):
    __tablename__ = "brokers"

    id = Column(String, primary_key=True, default=_uuid)
    slug = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    category = Column(String, nullable=True)
    website = Column(String, nullable=True)
    opt_out_url = Column(String, nullable=True)
    adapter_path = Column(String, nullable=True)
    notes = Column(Text, nullable=True)
    enabled = Column(Boolean, default=True)

    jobs = relationship("RemovalJob", back_populates="broker")


class RemovalJob(Base):
    __tablename__ = "removal_jobs"

    id = Column(String, primary_key=True, default=_uuid)
    user_id = Column(String, ForeignKey("users.id"), nullable=False)
    profile_id = Column(String, ForeignKey("profiles.id"), nullable=False)
    broker_id = Column(String, ForeignKey("brokers.id"), nullable=False)
    status = Column(Enum(JobStatus), default=JobStatus.PENDING, index=True)
    attempts = Column(Integer, default=0)
    last_error = Column(Text, nullable=True)
    result_summary = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)

    user = relationship("User", back_populates="jobs")
    profile = relationship("Profile", back_populates="jobs")
    broker = relationship("Broker", back_populates="jobs")