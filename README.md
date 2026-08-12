# HabotConnect — LSA Booking API

**Candidate:** [Priyanka Gore]
**Contact:** [priyankagore1507@gmail.com]

## Project Introduction

This is a backend prototype for HabotConnect's platform connecting parents with
Learning Support Assistants (LSAs) for children with learning difficulties.
It is built with Python, Flask, and SQLAlchemy, using SQLite as the database.

## Architecture

This project follows the **Flask MVC-style pattern**:
- **Model** — `models.py` (Parent, LSAProfile, BookingRequest — SQLAlchemy ORM models)
- **View/Controller** — `app.py` (Flask route functions that handle requests and responses)
- There is no separate template layer since this is a pure JSON REST API (no HTML pages).

## Setup Instructions

1. Clone the repository:
git clone https://github.com/pinkugore/habot-booking-api.git
cd habot-booking-api
2. Install dependencies:
3. Seed sample data:
4. Run the app:
5. The API will be available at `http://127.0.0.1:5000`

## Database Relationships

- **Parent** (1) → (Many) **BookingRequest**
- **LSAProfile** (1) → (Many) **BookingRequest**
- Each `BookingRequest` has a foreign key to one `Parent` and one `LSAProfile`.
- `LSAProfile.is_available` and `BookingRequest.status` are indexed since they
  are frequently filtered on (e.g. during search and overlap checks).

## API Documentation

### `POST /api/v1/bookings/`
Creates a new booking. Validates that the parent and LSA exist, and rejects
overlapping time slots for the same LSA (double-booking prevention).

**Request body:**
```json
{
  "parent_id": 1,
  "lsa_id": 1,
  "start_time": "2026-08-13T10:00:00",
  "end_time": "2026-08-13T11:00:00"
}
```

**Responses:** `201 Created`, `400 Bad Request`, `404 Not Found`, `409 Conflict` (overlap)

### `GET /api/v1/lsas/search/?skill=dyslexia`
Returns available LSAs, optionally filtered by skill.

### `POST /api/v1/payments/webhook/`
Simulated payment gateway callback. Updates booking status.

**Request body:**
```json
{
  "booking_id": 1,
  "payment_status": "success"
}
```
Transitions: `PENDING → CONFIRMED` (success) or `PENDING → FAILED` (failed).

## Query Optimization Explanation

The LSA search endpoint (`GET /api/v1/lsas/search/`) avoids the N+1 query
problem by applying all filters (`is_available`, `skills`) directly in a
**single SQLAlchemy query** at the database level, rather than fetching all
rows and filtering/looping in Python. Indexes on `is_available` and `status`
further speed up lookups on these frequently-queried columns.

## Testing

6. Run tests with:
pytest test_app.py -v
7 automated tests cover:
- Home route
- Successful booking creation
- Missing required field (validation)
- Booking with non-existent parent (404)
- Overlapping/double-booking rejection (409)
- LSA search by skill
- Payment webhook status transition

## Mock External Service

`payment_service.py` simulates a payment gateway call using Python's
`requests` library (POST to a mock endpoint), with exception handling and
logging for failures.