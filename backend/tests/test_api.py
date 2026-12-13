"""Basic tests for DataBreachShield backend."""
import json
import os
import tempfile

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.security import PIIEncryptor, hash_password, verify_password
from app.models import Base

# Use shared in-memory SQLite with StaticPool so all connections share state
TEST_DB_URL = "sqlite://"
engine = create_engine(
    TEST_DB_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create tables
Base.metadata.create_all(bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


from app.main import app
from app.core.database import get_db

app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)


def test_health():
    resp = client.get("/api/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_register_and_login():
    # Register
    resp = client.post("/api/auth/register", json={
        "email": "test@example.com",
        "password": "testpassword123",
        "display_name": "Test User",
    })
    assert resp.status_code == 201
    data = resp.json()
    assert data["email"] == "test@example.com"

    # Login
    resp = client.post("/api/auth/token", data={
        "username": "test@example.com",
        "password": "testpassword123",
    })
    assert resp.status_code == 200
    assert "access_token" in resp.json()


def test_pii_encryption_roundtrip():
    enc = PIIEncryptor(key_file=os.path.join(tempfile.mkdtemp(), ".enc_key"))
    original = {"full_name": "John Doe", "email": "john@example.com", "phones": ["555-1234"]}
    encrypted = enc.encrypt_dict(original)
    assert encrypted["full_name"] != "John Doe"
    decrypted = enc.decrypt_dict(encrypted)
    assert decrypted == original


def test_password_hashing():
    hashed = hash_password("mysecret")
    assert verify_password("mysecret", hashed)
    assert not verify_password("wrong", hashed)