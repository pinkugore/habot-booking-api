from app import app
from extensions import db
from models import Parent, LSAProfile


with app.app_context():

    p1 = Parent(
        name="Asha Rao",
        email="asha@example.com",
        phone="9999999999"
    )

    lsa1 = LSAProfile(
        name="Meera Shah",
        email="meera@example.com",
        skills="dyslexia,autism",
        is_available=True
    )

    lsa2 = LSAProfile(
        name="John Paul",
        email="john@example.com",
        skills="adhd,dyslexia",
        is_available=True
    )

    db.session.add_all([
        p1,
        lsa1,
        lsa2
    ])

    db.session.commit()

    print("Seed data added!")