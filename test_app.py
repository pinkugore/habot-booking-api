import pytest

from app import app, db
from models import Parent, LSAProfile


@pytest.fixture
def client():
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
    app.config["TESTING"] = True

    with app.app_context():

        db.create_all()

        parent = Parent(
            name="Test Parent",
            email="parent@test.com",
            phone="1234567890"
        )

        lsa = LSAProfile(
            name="Test LSA",
            email="lsa@test.com",
            skills="reading",
            is_available=True
        )

        db.session.add_all([parent, lsa])
        db.session.commit()

        yield app.test_client()

        db.session.remove()
        db.drop_all()


# Test 1
def test_home_page(client):
    response = client.get("/")

    assert response.status_code == 200


# Test 2
def test_create_booking_success(client):
    response = client.post("/api/v1/bookings/", json={
        "parent_id": 1,
        "lsa_id": 1,
        "start_time": "2026-08-13T10:00:00",
        "end_time": "2026-08-13T11:00:00"
    })

    assert response.status_code == 201
    assert response.get_json()["status"] == "PENDING"


# Test 3
def test_create_booking_missing_field(client):
    response = client.post("/api/v1/bookings/", json={
        "parent_id": 1,
        "lsa_id": 1,
        "start_time": "2026-08-13T10:00:00"
    })

    assert response.status_code == 400


# Test 4
def test_create_booking_invalid_parent(client):
    response = client.post("/api/v1/bookings/", json={
        "parent_id": 999,
        "lsa_id": 1,
        "start_time": "2026-08-13T10:00:00",
        "end_time": "2026-08-13T11:00:00"
    })

    assert response.status_code == 404


# Test 5
def test_create_booking_overlap_rejected(client):

    # First booking
    client.post("/api/v1/bookings/", json={
        "parent_id": 1,
        "lsa_id": 1,
        "start_time": "2026-08-13T10:00:00",
        "end_time": "2026-08-13T11:00:00"
    })

    # Second booking with overlapping time
    response = client.post("/api/v1/bookings/", json={
        "parent_id": 1,
        "lsa_id": 1,
        "start_time": "2026-08-13T10:30:00",
        "end_time": "2026-08-13T11:30:00"
    })

    assert response.status_code == 409