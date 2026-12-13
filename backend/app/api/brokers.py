from typing import List

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models import Broker, User
from app.services import broker_service

router = APIRouter(prefix="/api/brokers", tags=["brokers"])


class BrokerOut(BaseModel):
    id: str
    slug: str
    name: str
    category: str | None
    website: str | None
    opt_out_url: str | None
    notes: str | None
    enabled: bool

    class Config:
        from_attributes = True


@router.get("", response_model=List[BrokerOut])
def list_brokers(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    brokers = broker_service.list_brokers(db, enabled_only=True)
    return [BrokerOut.model_validate(b) for b in brokers]


@router.get("/{broker_id}", response_model=BrokerOut)
def get_broker(broker_id: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    broker = broker_service.get_broker(db, broker_id)
    if not broker:
        raise HTTPException(status_code=404, detail="Broker not found")
    return BrokerOut.model_validate(broker)


@router.post("/sync", response_model=dict)
def sync_catalog(db: Session = Depends(get_db)):
    """Re-sync broker catalog from adapter YAML files."""
    from app.core.config import get_settings

    settings = get_settings()
    count = broker_service.sync_catalog(db, settings.adapter_catalog_dir)
    return {"synced": count}