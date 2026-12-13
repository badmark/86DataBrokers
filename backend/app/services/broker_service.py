"""Broker catalog: load from adapter YAML files + DB overrides."""
from __future__ import annotations

import os
from typing import Dict, List, Optional

import yaml
from sqlalchemy.orm import Session

from app.models import Broker


def _adapter_files(catalog_dir: str) -> List[str]:
    if not os.path.isdir(catalog_dir):
        return []
    files = []
    for root, _, filenames in os.walk(catalog_dir):
        for fn in sorted(filenames):
            if fn.endswith((".yml", ".yaml")):
                files.append(os.path.join(root, fn))
    return files


def load_adapter_yaml(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def sync_catalog(db: Session, catalog_dir: str) -> int:
    """Upsert brokers from adapter YAML files. Returns count synced."""
    count = 0
    for path in _adapter_files(catalog_dir):
        try:
            data = load_adapter_yaml(path)
        except Exception:
            continue
        slug = data.get("slug")
        if not slug:
            continue
        broker = db.query(Broker).filter(Broker.slug == slug).first()
        if not broker:
            broker = Broker(slug=slug)
            db.add(broker)
        broker.name = data.get("name", slug)
        broker.category = data.get("category")
        broker.website = data.get("website")
        broker.opt_out_url = data.get("opt_out_url")
        broker.adapter_path = path
        broker.notes = data.get("notes")
        broker.enabled = data.get("enabled", True)
        count += 1
    db.commit()
    return count


def list_brokers(db: Session, enabled_only: bool = True) -> List[Broker]:
    q = db.query(Broker)
    if enabled_only:
        q = q.filter(Broker.enabled == True)  # noqa: E712
    return q.order_by(Broker.name).all()


def get_broker(db: Session, broker_id: str) -> Optional[Broker]:
    return db.query(Broker).filter(Broker.id == broker_id).first()


def get_broker_by_slug(db: Session, slug: str) -> Optional[Broker]:
    return db.query(Broker).filter(Broker.slug == slug).first()