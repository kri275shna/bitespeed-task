import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from main import app
from database import Base, get_db

SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base.metadata.create_all(bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

@pytest.fixture(autouse=True)
def wipe_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

def test_create_new_primary():
    response = client.post("/identify", json={"email": "lorraine@hillvalley.edu", "phoneNumber": "123456"})
    assert response.status_code == 200
    data = response.json()
    assert data["contact"]["primaryContatctId"] == 1
    assert data["contact"]["emails"] == ["lorraine@hillvalley.edu"]
    assert data["contact"]["phoneNumbers"] == ["123456"]
    assert data["contact"]["secondaryContactIds"] == []

def test_create_secondary():
    client.post("/identify", json={"email": "lorraine@hillvalley.edu", "phoneNumber": "123456"})
    
    response = client.post("/identify", json={"email": "mcfly@hillvalley.edu", "phoneNumber": "123456"})
    assert response.status_code == 200
    data = response.json()
    assert data["contact"]["primaryContatctId"] == 1
    assert data["contact"]["emails"] == ["lorraine@hillvalley.edu", "mcfly@hillvalley.edu"]
    assert data["contact"]["phoneNumbers"] == ["123456"]
    assert data["contact"]["secondaryContactIds"] == [2]

def test_primary_to_secondary_conversion():
    client.post("/identify", json={"email": "george@hillvalley.edu", "phoneNumber": "919191"})
    client.post("/identify", json={"email": "biffsucks@hillvalley.edu", "phoneNumber": "717171"})
    
    response = client.post("/identify", json={"email": "george@hillvalley.edu", "phoneNumber": "717171"})
    assert response.status_code == 200
    data = response.json()
    
    # 1 is older, so 1 is primary, 2 becomes secondary
    assert data["contact"]["primaryContatctId"] == 1
    assert data["contact"]["emails"] == ["george@hillvalley.edu", "biffsucks@hillvalley.edu"]
    assert data["contact"]["phoneNumbers"] == ["919191", "717171"]
    assert data["contact"]["secondaryContactIds"] == [2]

def test_identical_request_returns_same():
    client.post("/identify", json={"email": "george@hillvalley.edu", "phoneNumber": "919191"})
    response = client.post("/identify", json={"email": "george@hillvalley.edu", "phoneNumber": "919191"})
    
    assert response.status_code == 200
    data = response.json()
    
    # no new contact should be created
    assert data["contact"]["primaryContatctId"] == 1
    assert data["contact"]["emails"] == ["george@hillvalley.edu"]
    assert data["contact"]["phoneNumbers"] == ["919191"]
    assert data["contact"]["secondaryContactIds"] == []
