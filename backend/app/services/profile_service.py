"""Profile CRUD with PII encryption at rest."""
from typing import List, Optional

from sqlalchemy.orm import Session

from app.core.security import PIIEncryptor
from app.models import Profile

_encryptor = PIIEncryptor()

# Fields that must be present for a removal request to be meaningful
REQUIRED_PII_FIELDS = ["full_name"]


def _validate_pii(pii: dict) -> None:
    missing = [f for f in REQUIRED_PII_FIELDS if not pii.get(f)]
    if missing:
        raise ValueError(f"Missing required PII fields: {', '.join(missing)}")


def create_profile(db: Session, user_id: str, label: str, pii: dict) -> Profile:
    _validate_pii(pii)
    encrypted = _encryptor.encrypt_dict(pii)
    profile = Profile(user_id=user_id, label=label, pii_encrypted=encrypted)
    db.add(profile)
    db.commit()
    db.refresh(profile)
    return profile


def list_profiles(db: Session, user_id: str) -> List[Profile]:
    return db.query(Profile).filter(Profile.user_id == user_id).all()


def get_profile(db: Session, profile_id: str, user_id: str) -> Optional[Profile]:
    return (
        db.query(Profile)
        .filter(Profile.id == profile_id, Profile.user_id == user_id)
        .first()
    )


def get_profile_pii(db: Session, profile_id: str, user_id: str) -> Optional[dict]:
    profile = get_profile(db, profile_id, user_id)
    if not profile:
        return None
    return _encryptor.decrypt_dict(json.loads(profile.pii_encrypted))


def update_profile(db: Session, profile_id: str, user_id: str, label: str, pii: dict) -> Optional[Profile]:
    profile = get_profile(db, profile_id, user_id)
    if not profile:
        return None
    _validate_pii(pii)
    profile.label = label
    profile.pii_encrypted = _encryptor.encrypt_dict(pii)
    db.commit()
    db.refresh(profile)
    return profile


def delete_profile(db: Session, profile_id: str, user_id: str) -> bool:
    profile = get_profile(db, profile_id, user_id)
    if not profile:
        return False
    db.delete(profile)
    db.commit()
    return True


import json  # local import to avoid circular at module load

# Re-export decrypt for services that already have the blob
def decrypt_pii_blob(blob: str) -> dict:
    return _encryptor.decrypt_dict(json.loads(blob))