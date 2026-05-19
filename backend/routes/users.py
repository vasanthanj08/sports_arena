from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from db import db
from models.user import User
from models.booking import Booking

users_bp = Blueprint("users", __name__, url_prefix="/api/users")


@users_bp.route("/me", methods=["GET"])
@jwt_required()
def get_me():
    identity = get_jwt_identity()
    user = User.query.get_or_404(identity["id"])
    return jsonify(user.to_dict()), 200


@users_bp.route("/me", methods=["PUT"])
@jwt_required()
def update_me():
    identity = get_jwt_identity()
    user = User.query.get_or_404(identity["id"])
    data = request.get_json() or {}

    user.name = data.get("name", user.name).strip()
    user.mobile = data.get("mobile", user.mobile)
    user.avatar = data.get("avatar", user.avatar)

    if data.get("new_password") and data.get("current_password"):
        if not user.check_password(data["current_password"]):
            return jsonify({"error": "Current password is incorrect"}), 400
        user.set_password(data["new_password"])

    db.session.commit()
    return jsonify({"message": "Profile updated", "user": user.to_dict()}), 200


@users_bp.route("/dashboard", methods=["GET"])
@jwt_required()
def dashboard():
    """Stats consumed by userdashboard.html"""
    identity = get_jwt_identity()
    user = User.query.get_or_404(identity["id"])

    total = Booking.query.filter_by(user_id=user.id).count()
    upcoming = Booking.query.filter_by(user_id=user.id, status="confirmed").count()
    completed = Booking.query.filter_by(user_id=user.id, status="completed").count()
    cancelled = Booking.query.filter_by(user_id=user.id, status="cancelled").count()
    total_spent = (
        db.session.query(db.func.sum(Booking.amount))
        .filter(Booking.user_id == user.id, Booking.status != "cancelled")
        .scalar() or 0
    )

    recent = (
        Booking.query
        .filter_by(user_id=user.id)
        .order_by(Booking.created_at.desc())
        .limit(5)
        .all()
    )

    return jsonify({
        "user": user.to_dict(),
        "stats": {
            "total_bookings": total,
            "upcoming": upcoming,
            "completed": completed,
            "cancelled": cancelled,
            "total_spent": round(total_spent, 2),
        },
        "recent_bookings": [b.to_dict(include_details=True) for b in recent],
    }), 200


@users_bp.route("/wallet", methods=["GET"])
@jwt_required()
def wallet():
    """Wallet balance and transactions — powers wallet.html"""
    from models.wallet import Wallet, Transaction
    identity = get_jwt_identity()
    w = Wallet.query.filter_by(user_id=identity["id"]).first()
    if not w:
        return jsonify({"balance": 0, "transactions": []}), 200

    txs = (
        Transaction.query
        .filter_by(wallet_id=w.id)
        .order_by(Transaction.created_at.desc())
        .all()
    )
    return jsonify({
        "wallet": w.to_dict(),
        "transactions": [t.to_dict() for t in txs],
    }), 200
