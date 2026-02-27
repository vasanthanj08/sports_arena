from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from db import db
from models.slot import Slot
from models.turf import Turf

slots_bp = Blueprint("slots", __name__, url_prefix="/api/slots")


@slots_bp.route("", methods=["GET"])
def get_slots():
    """
    Public — get available slots for a turf.
    Query params: turf_id (required), date (optional YYYY-MM-DD to exclude booked)
    """
    turf_id = request.args.get("turf_id", type=int)
    if not turf_id:
        return jsonify({"error": "turf_id is required"}), 400

    slots = Slot.query.filter_by(turf_id=turf_id).order_by(Slot.hour).all()
    return jsonify([s.to_dict() for s in slots]), 200


@slots_bp.route("/owner", methods=["GET"])
@jwt_required()
def owner_slots():
    """All slots for owner's turfs — powers slotmanagement.html"""
    identity = get_jwt_identity()
    if identity["role"] not in ("owner", "admin"):
        return jsonify({"error": "Owner access required"}), 403

    turf_id = request.args.get("turf_id", type=int)
    q = Slot.query.join(Turf).filter(Turf.owner_id == identity["id"])
    if turf_id:
        q = q.filter(Slot.turf_id == turf_id)

    slots = q.order_by(Slot.turf_id, Slot.hour).all()
    return jsonify([s.to_dict() for s in slots]), 200


@slots_bp.route("/<int:slot_id>", methods=["PUT"])
@jwt_required()
def update_slot(slot_id):
    """Toggle availability and update price — powers slotmanagement.html"""
    identity = get_jwt_identity()
    if identity["role"] not in ("owner", "admin"):
        return jsonify({"error": "Owner access required"}), 403

    slot = Slot.query.get_or_404(slot_id)
    # Verify the slot belongs to this owner
    if slot.turf.owner_id != identity["id"] and identity["role"] != "admin":
        return jsonify({"error": "Not your slot"}), 403

    data = request.get_json() or {}
    if "is_available" in data:
        slot.is_available = bool(data["is_available"])
    if "price" in data:
        slot.price = float(data["price"])
    if "is_peak" in data:
        slot.is_peak = bool(data["is_peak"])

    db.session.commit()
    return jsonify({"message": "Slot updated", "slot": slot.to_dict()}), 200
