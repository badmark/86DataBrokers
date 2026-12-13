from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models import Profile, User
from app.services import profile_service

router = APIRouter(prefix="/api/profiles", tags=["profiles"])


class PIIIn(BaseModel):
    full_name: str
    email: Optional[str] = None
    phones: List[str] = []
    addresses: List[dict] = []
    date_of_birth: Optional[str] = None
    ssn_last4: Optional[str] = None


class ProfileCreate(BaseModel):
    label: str
    pii: PIIIn


class ProfileOut(BaseModel):
    id: str
    label: str
    created_at: str

    class Config:
        from_attributes = True


class ProfileDetail(ProfileOut):
    pii: dict


@router.get("", response_model=List[ProfileOut])
def list_profiles(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    profiles = profile_service.list_profiles(db, user.id)
    result = []
    for p in profiles:
        result.append(ProfileOut(id=p.id, label=p.label, created_at=str(p.created_at)))
    return result


@router.post("", response_model=ProfileOut, status_code=201)
def create_profile(body: ProfileCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    profile = profile_service.create_profile(db, user.id, body.label, body.pii.model_dump())
    return ProfileOut(id=profile.id, label=profile.label, created_at=str(profile.created_at))


@router.get("/{profile_id}", response_model=ProfileDetail)
def get_profile(profile_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    pii = profile_service.get_profile_pii(db, profile_id, user.id)
    if pii is None:
        raise HTTPException(status_code=404, detail="Profile not found")
    p = profile_service.get_profile(db, profile_id, user.id)
    return ProfileDetail(id=p.id, label=p.label, created_at=str(p.created_at), pii=pii)


@router.put("/{profile_id}", response_model=ProfileOut)
def update_profile(profile_id: str, body: ProfileCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    profile = profile_service.update_profile(db, profile_id, user.id, body.label, body.pii.model_dump())
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    return ProfileOut(id=profile.id, label=profile.label, created_at=str(profile.created_at))


@router.delete("/{profile_id}", status_code=204)
def delete_profile(profile_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if not profile_service.delete_profile(db, profile_id, user.id):
        raise HTTPException(status_code=404, detail="Profile not found")