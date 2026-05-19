"""
Populate the database with demo data for development.
Run:  python seed.py
"""
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from app import create_app
from db import db
from models.user import User
from models.turf import Turf
from models.slot import Slot
from models.booking import Booking
from models.wallet import Wallet, Transaction, Review
from datetime import date, datetime, timedelta
import uuid


def seed():
    app = create_app()
    with app.app_context():
        # Clear existing data
        db.drop_all()
        db.create_all()

        # ── Users ──────────────────────────────────────────────
        player = User(name="John Doe", email="john@test.com", mobile="9876543210", role="player")
        player.set_password("password123")

        owner = User(name="Ravi Kumar", email="owner@test.com", mobile="9876543211", role="owner")
        owner.set_password("password123")

        admin = User(name="Admin User", email="admin@test.com", mobile="9876543212", role="admin")
        admin.set_password("password123")

        db.session.add_all([player, owner, admin])
        db.session.flush()

        # ── Wallets ────────────────────────────────────────────
        player_wallet = Wallet(user_id=player.id, balance=500.0)
        owner_wallet = Wallet(user_id=owner.id, balance=1200.0)
        admin_wallet = Wallet(user_id=admin.id, balance=0.0)
        db.session.add_all([player_wallet, owner_wallet, admin_wallet])
        db.session.flush()

        # ── Turfs ──────────────────────────────────────────────
        turf1 = Turf(
            owner_id=owner.id,
            name="Champions Arena - Turf A",
            description="Premium 5-a-side football turf with FIFA-approved artificial grass and floodlights.",
            location="Downtown, Sector 12, T. Nagar",
            city="Chennai",
            latitude=13.0418,
            longitude=80.2341,
            sport="Football",
            capacity=10,
            price_per_hour=50.0,
            image_url="https://images.unsplash.com/photo-1551958219-acbc608c6377?q=80&w=600",
            status="active",
            rating=4.8,
            total_reviews=120,
        )

        turf2 = Turf(
            owner_id=owner.id,
            name="Smashers Badminton Club",
            description="Indoor badminton courts with wooden flooring and air conditioning.",
            location="Velachery Main Road",
            city="Chennai",
            latitude=12.9815,
            longitude=80.2180,
            sport="Badminton",
            capacity=4,
            price_per_hour=30.0,
            image_url="https://images.unsplash.com/photo-1626225967045-9410dd99fa70?q=80&w=600",
            status="active",
            rating=4.9,
            total_reviews=85,
        )

        turf3 = Turf(
            owner_id=owner.id,
            name="Power Six Cricket Nets",
            description="Professional cricket practice nets with bowling machines.",
            location="Anna Nagar, 2nd Avenue",
            city="Chennai",
            latitude=13.0850,
            longitude=80.2101,
            sport="Cricket",
            capacity=6,
            price_per_hour=40.0,
            image_url="https://images.unsplash.com/photo-1531415074968-036ba1b575da?q=80&w=600",
            status="active",
            rating=4.6,
            total_reviews=60,
        )

        turf4 = Turf(
            owner_id=owner.id,
            name="United Turf Hub",
            description="Multi-sport turf with football and tennis facilities.",
            location="Adyar, Lattice Bridge Road",
            city="Chennai",
            latitude=13.0033,
            longitude=80.2550,
            sport="Football",
            capacity=12,
            price_per_hour=45.0,
            image_url="https://images.unsplash.com/photo-1574629810360-7efbbe195018?q=80&w=600",
            status="active",
            rating=4.5,
            total_reviews=40,
        )

        db.session.add_all([turf1, turf2, turf3, turf4])
        db.session.flush()

        # ── Default Slots for each turf ────────────────────────
        DEFAULT_SLOTS = [
            ("06:00 AM", 6), ("07:00 AM", 7), ("08:00 AM", 8), ("09:00 AM", 9),
            ("10:00 AM", 10), ("11:00 AM", 11), ("12:00 PM", 12), ("01:00 PM", 13),
            ("02:00 PM", 14), ("03:00 PM", 15), ("04:00 PM", 16), ("05:00 PM", 17),
            ("06:00 PM", 18), ("07:00 PM", 19), ("08:00 PM", 20), ("09:00 PM", 21),
            ("10:00 PM", 22),
        ]
        PEAK_HOURS = {17, 18, 19, 20, 21}

        all_slots = {}
        for turf in [turf1, turf2, turf3, turf4]:
            all_slots[turf.id] = []
            for label, hour in DEFAULT_SLOTS:
                price = turf.price_per_hour * 1.5 if hour in PEAK_HOURS else turf.price_per_hour
                slot = Slot(
                    turf_id=turf.id,
                    time_label=label,
                    hour=hour,
                    price=price,
                    is_peak=(hour in PEAK_HOURS),
                    is_available=True,
                )
                db.session.add(slot)
                all_slots[turf.id].append(slot)

        db.session.flush()

        # ── Bookings ───────────────────────────────────────────
        today = date.today()

        booking1 = Booking(
            booking_ref="BK-A1B2C3",
            user_id=player.id,
            turf_id=turf1.id,
            slot_id=all_slots[turf1.id][11].id,  # 06:00 PM
            booking_date=today + timedelta(days=1),
            amount=75.0,
            status="confirmed",
            payment_method="wallet",
        )

        booking2 = Booking(
            booking_ref="BK-D4E5F6",
            user_id=player.id,
            turf_id=turf2.id,
            slot_id=all_slots[turf2.id][3].id,  # 09:00 AM
            booking_date=today + timedelta(days=3),
            amount=30.0,
            status="confirmed",
            payment_method="wallet",
        )

        booking3 = Booking(
            booking_ref="BK-G7H8I9",
            user_id=player.id,
            turf_id=turf1.id,
            slot_id=all_slots[turf1.id][5].id,  # 11:00 AM
            booking_date=today - timedelta(days=5),
            amount=50.0,
            status="completed",
            payment_method="wallet",
        )

        booking4 = Booking(
            booking_ref="BK-J0K1L2",
            user_id=player.id,
            turf_id=turf3.id,
            slot_id=all_slots[turf3.id][8].id,  # 02:00 PM
            booking_date=today - timedelta(days=10),
            amount=40.0,
            status="cancelled",
            payment_method="wallet",
        )

        db.session.add_all([booking1, booking2, booking3, booking4])
        db.session.flush()

        # ── Transactions ───────────────────────────────────────
        tx1 = Transaction(
            wallet_id=player_wallet.id,
            type="credit",
            amount=1000.0,
            description="Initial wallet top-up",
            method="upi",
            reference_id="TOPUP-001",
            created_at=datetime.utcnow() - timedelta(days=30),
        )
        tx2 = Transaction(
            wallet_id=player_wallet.id,
            type="debit",
            amount=75.0,
            description=f"Booking at Champions Arena - 06:00 PM",
            method="wallet",
            reference_id="BK-A1B2C3",
            created_at=datetime.utcnow() - timedelta(days=1),
        )
        tx3 = Transaction(
            wallet_id=player_wallet.id,
            type="debit",
            amount=30.0,
            description=f"Booking at Smashers Badminton - 09:00 AM",
            method="wallet",
            reference_id="BK-D4E5F6",
            created_at=datetime.utcnow() - timedelta(hours=6),
        )
        tx4 = Transaction(
            wallet_id=player_wallet.id,
            type="debit",
            amount=50.0,
            description=f"Booking at Champions Arena - 11:00 AM",
            method="wallet",
            reference_id="BK-G7H8I9",
            created_at=datetime.utcnow() - timedelta(days=5),
        )
        tx5 = Transaction(
            wallet_id=player_wallet.id,
            type="credit",
            amount=40.0,
            description=f"Refund – cancelled booking BK-J0K1L2",
            method="wallet",
            reference_id="BK-J0K1L2",
            created_at=datetime.utcnow() - timedelta(days=9),
        )

        db.session.add_all([tx1, tx2, tx3, tx4, tx5])

        # ── Reviews ────────────────────────────────────────────
        review1 = Review(
            turf_id=turf1.id,
            user_id=player.id,
            booking_id=booking3.id,
            rating=5,
            comment="Excellent turf! Well-maintained grass and great floodlights for evening games.",
            owner_reply="Thank you for the kind words! See you again soon.",
            created_at=datetime.utcnow() - timedelta(days=4),
        )

        review2 = Review(
            turf_id=turf2.id,
            user_id=player.id,
            booking_id=None,
            rating=4,
            comment="Great badminton courts. AC could be a bit cooler though.",
            created_at=datetime.utcnow() - timedelta(days=2),
        )

        db.session.add_all([review1, review2])
        db.session.commit()

        print("[OK] Database seeded successfully!")
        print(f"   Players:  john@test.com / password123")
        print(f"   Owners:   owner@test.com / password123")
        print(f"   Admins:   admin@test.com / password123")
        print(f"   Turfs:    {turf1.name}, {turf2.name}, {turf3.name}, {turf4.name}")
        print(f"   Bookings: 4 bookings created")
        print(f"   Wallet:   Rs.{player_wallet.balance} balance for player")


if __name__ == "__main__":
    seed()
