from flask import Flask, request, jsonify
from extensions import db


app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///habot.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)


# Home
@app.route("/")
def home():
    return "Habot Booking API is running!"


# Search LSAs
@app.route("/api/v1/lsas/search/", methods=["GET"])
def search_lsas():

    from models import LSAProfile

    skill = request.args.get("skill")

    query = LSAProfile.query.filter(
        LSAProfile.is_available == True
    )

    if skill:
        query = query.filter(
            LSAProfile.skills.ilike(f"%{skill}%")
        )

    lsas = query.all()

    result = []

    for lsa in lsas:
        result.append({
            "id": lsa.id,
            "name": lsa.name,
            "skills": lsa.skills,
            "is_available": lsa.is_available
        })

    return jsonify(result), 200


# Create booking
@app.route("/api/v1/bookings/", methods=["POST"])
def create_booking():

    from models import Parent, LSAProfile, BookingRequest
    from datetime import datetime

    data = request.get_json()

    required_fields = [
        "parent_id",
        "lsa_id",
        "start_time",
        "end_time"
    ]

    for field in required_fields:

        if field not in data:
            return jsonify({
                "error": f"Missing field: {field}"
            }), 400

    # Check parent
    parent = db.session.get(
        Parent,
        data["parent_id"]
    )

    if not parent:
        return jsonify({
            "error": "Parent not found"
        }), 404

    # Check LSA
    lsa = db.session.get(
        LSAProfile,
        data["lsa_id"]
    )

    if not lsa:
        return jsonify({
            "error": "LSA not found"
        }), 404

    # Convert date and time
    try:

        start_time = datetime.fromisoformat(
            data["start_time"]
        )

        end_time = datetime.fromisoformat(
            data["end_time"]
        )

    except ValueError:

        return jsonify({
            "error": "Invalid datetime format"
        }), 400

    # Check time
    if start_time >= end_time:

        return jsonify({
            "error": "start_time must be before end_time"
        }), 400

    # Check overlapping booking
    overlapping = BookingRequest.query.filter(
        BookingRequest.lsa_id == data["lsa_id"],
        BookingRequest.status != "FAILED",
        BookingRequest.start_time < end_time,
        BookingRequest.end_time > start_time
    ).first()

    if overlapping:

        return jsonify({
            "error": "LSA is already booked in this time slot"
        }), 409

    # Create booking
    new_booking = BookingRequest(
        parent_id=data["parent_id"],
        lsa_id=data["lsa_id"],
        start_time=start_time,
        end_time=end_time,
        status="PENDING"
    )

    db.session.add(new_booking)
    db.session.commit()

    return jsonify({
        "id": new_booking.id,
        "parent_id": new_booking.parent_id,
        "lsa_id": new_booking.lsa_id,
        "start_time": new_booking.start_time.isoformat(),
        "end_time": new_booking.end_time.isoformat(),
        "status": new_booking.status
    }), 201


# Start application
if __name__ == "__main__":

    from models import Parent, LSAProfile, BookingRequest

    with app.app_context():
        db.create_all()

    app.run(debug=True)