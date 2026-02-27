from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from db import db
from models.booking import Booking
from models.slot import Slot
from models.turf import Turf
from models.wallet import Wallet, Transaction
from datetime import date
import uuid

bookings_bp = Blueprint("bookings", __name__, url_prefix="/api/bookings")


def _generate_ref():
    return "BK-" + str(uuid.uuid4()).split("-")[0].upper()[:6]


@bookings_bp.route("", methods=["POST"])
@jwt_required()
def create_booking():
    """
    Create a booking, deduct from wallet.
    Body: { turf_id, slot_id, booking_date, payment_method? }
    """
    identity = get_jwt_identity()
    data = request.get_json() or {}

    turf_id = data.get("turf_id")
    slot_id = data.get("slot_id")
    booking_date_str = data.get("booking_date")   # "YYYY-MM-DD"
    payment_method = data.get("payment_method", "wallet")

    if not all([turf_id, slot_id, booking_date_str]):
        return jsonify({"error": "turf_id, slot_id, and booking_date are required"}), 400

    try:
        booking_date = date.fromisoformat(booking_date_str)
    except ValueError:
        return jsonify({"error": "Invalid date format. Use YYYY-MM-DD"}), 400

    slot = Slot.query.get_or_404(slot_id)
    turf = Turf.query.get_or_404(turf_id)

    if not slot.is_available:
        return jsonify({"error": "Slot is not available"}), 409

    # Check for duplicate booking on same date + slot
    conflict = Booking.query.filter_by(
        turf_id=turf_id, slot_id=slot_id, booking_date=booking_date, status="confirmed"
    ).first()
    if conflict:
        return jsonify({"error": "This slot is already booked for the selected date"}), 409

    amount = slot.price

    if payment_method == "wallet":
        wallet = Wallet.query.filter_by(user_id=identity["id"]).first()
        if not wallet or wallet.balance < amount:
            return jsonify({"error": "Insufficient wallet balance"}), 402
        wallet.balance -= amount
        tx = Transaction(
            wallet_id=wallet.id,
            type="debit",
            amount=amount,
            description=f"Booking at {turf.name} – {slot.time_label}",
            method="wallet",
        )
        db.session.add(tx)

    booking = Booking(
        booking_ref=_generate_ref(),
        user_id=identity["id"],
        turf_id=turf_id,
        slot_id=slot_id,
        booking_date=booking_date,
        amount=amount,
        status="confirmed",
        payment_method=payment_method,
    )
    db.session.add(booking)
    db.session.commit()
    return jsonify({"message": "Booking confirmed!", "booking": booking.to_dict(include_details=True)}), 201


@bookings_bp.route("/me", methods=["GET"])
@jwt_required()
def my_bookings():
    """User's own bookings — powers mybookings.html and mybooking.html"""
    identity = get_jwt_identity()
    status_filter = request.args.get("status")   # upcoming/confirmed/completed/cancelled

    q = Booking.query.filter_by(user_id=identity["id"])
    if status_filter:
        q = q.filter_by(status=status_filter)

    bookings = q.order_by(Booking.created_at.desc()).all()
    return jsonify([b.to_dict(include_details=True) for b in bookings]), 200


@bookings_bp.route("/owner", methods=["GET"])
@jwt_required()
def owner_bookings():
    """All bookings for owner's turfs — powers booking.html (owner side)"""
    identity = get_jwt_identity()
    if identity["role"] not in ("owner", "admin"):
        return jsonify({"error": "Owner access required"}), 403

    turf_ids = [t.id for t in Turf.query.filter_by(owner_id=identity["id"]).all()]
    if not turf_ids:
        return jsonify([]), 200

    status_filter = request.args.get("status")
    q = Booking.query.filter(Booking.turf_id.in_(turf_ids))
    if status_filter:
        q = q.filter_by(status=status_filter)

    bookings = q.order_by(Booking.created_at.desc()).all()
    return jsonify([b.to_dict(include_details=True) for b in bookings]), 200


@bookings_bp.route("/<int:booking_id>/cancel", methods=["PUT"])
@jwt_required()
def cancel_booking(booking_id):
    identity = get_jwt_identity()
    booking = Booking.query.get_or_404(booking_id)

    # Only the booking owner or an admin can cancel
    if booking.user_id != identity["id"] and identity["role"] != "admin":
        return jsonify({"error": "Not authorized"}), 403

    if booking.status != "confirmed":
        return jsonify({"error": "Only confirmed bookings can be cancelled"}), 400

    booking.status = "cancelled"

    # Refund to wallet
    wallet = Wallet.query.filter_by(user_id=booking.user_id).first()
    if wallet:
        wallet.balance += booking.amount
        tx = Transaction(
            wallet_id=wallet.id,
            type="credit",
            amount=booking.amount,
            description=f"Refund – cancelled booking {booking.booking_ref}",
            method="wallet",
        )
        db.session.add(tx)

    db.session.commit()
    return jsonify({"message": "Booking cancelled and refund issued", "booking": booking.to_dict()}), 200
