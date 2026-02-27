from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from db import db
from models.turf import Turf
from models.slot import Slot

turfs_bp = Blueprint("turfs", __name__, url_prefix="/api/turfs")

DEFAULT_SLOTS = [
    ("06:00 AM", 6), ("07:00 AM", 7), ("08:00 AM", 8), ("09:00 AM", 9),
    ("10:00 AM", 10), ("11:00 AM", 11), ("12:00 PM", 12), ("01:00 PM", 13),
    ("02:00 PM", 14), ("03:00 PM", 15), ("04:00 PM", 16), ("05:00 PM", 17),
    ("06:00 PM", 18), ("07:00 PM", 19), ("08:00 PM", 20), ("09:00 PM", 21),
    ("10:00 PM", 22),
]
PEAK_HOURS = {17, 18, 19, 20, 21}


def _require_owner_or_admin():
    identity = get_jwt_identity()
    if identity["role"] not in ("owner", "admin"):
        return None, (jsonify({"error": "Owner or Admin access required"}), 403)
    return identity, None


@turfs_bp.route("", methods=["GET"])
def list_turfs():
    """
    Public list — powers findvenues.html map + venue list.
    Query params: sport, city, max_price
    """
    sport = request.args.get("sport")
    city = request.args.get("city")
    max_price = request.args.get("max_price", type=float)

    q = Turf.query.filter_by(status="active")
    if sport:
        q = q.filter(Turf.sport.ilike(f"%{sport}%"))
    if city:
        q = q.filter(Turf.city.ilike(f"%{city}%"))
    if max_price is not None:
        q = q.filter(Turf.price_per_hour <= max_price)

    turfs = q.order_by(Turf.rating.desc()).all()
    return jsonify([t.to_dict(include_owner=True) for t in turfs]), 200


@turfs_bp.route("/<int:turf_id>", methods=["GET"])
def get_turf(turf_id):
    turf = Turf.query.get_or_404(turf_id)
    return jsonify(turf.to_dict(include_owner=True)), 200


@turfs_bp.route("/owner/mine", methods=["GET"])
@jwt_required()
def owner_turfs():
    """Owner's own turfs — powers myturfs.html + turfowner.html"""
    identity, err = _require_owner_or_admin()
    if err:
        return err
    turfs = Turf.query.filter_by(owner_id=identity["id"]).all()
    return jsonify([t.to_dict() for t in turfs]), 200


@turfs_bp.route("", methods=["POST"])
@jwt_required()
def create_turf():
    """Create a new turf and auto-generate default slots."""
    identity, err = _require_owner_or_admin()
    if err:
        return err

    data = request.get_json() or {}
    required = ["name", "location", "sport", "price_per_hour"]
    if not all(data.get(f) for f in required):
        return jsonify({"error": f"Required fields: {', '.join(required)}"}), 400

    turf = Turf(
        owner_id=identity["id"],
        name=data["name"].strip(),
        description=data.get("description", ""),
        location=data["location"].strip(),
        city=data.get("city", "Chennai").strip(),
        latitude=data.get("latitude"),
        longitude=data.get("longitude"),
        sport=data["sport"].strip(),
        capacity=data.get("capacity", 10),
        price_per_hour=float(data["price_per_hour"]),
        image_url=data.get("image_url"),
        status="active",
    )
    db.session.add(turf)
    db.session.flush()

    # Auto-create default slots for this turf
    for label, hour in DEFAULT_SLOTS:
        slot = Slot(
            turf_id=turf.id,
            time_label=label,
            hour=hour,
            price=float(data["price_per_hour"]),
            is_peak=(hour in PEAK_HOURS),
        )
        db.session.add(slot)

    db.session.commit()
    return jsonify({"message": "Turf created", "turf": turf.to_dict()}), 201


@turfs_bp.route("/<int:turf_id>", methods=["PUT"])
@jwt_required()
def update_turf(turf_id):
    identity, err = _require_owner_or_admin()
    if err:
        return err
    turf = Turf.query.get_or_404(turf_id)
    if turf.owner_id != identity["id"] and identity["role"] != "admin":
        return jsonify({"error": "Not your turf"}), 403

    data = request.get_json() or {}
    for field in ["name", "description", "location", "city", "sport", "capacity",
                  "price_per_hour", "image_url", "status", "latitude", "longitude"]:
        if field in data:
            setattr(turf, field, data[field])

    db.session.commit()
    return jsonify({"message": "Turf updated", "turf": turf.to_dict()}), 200


@turfs_bp.route("/<int:turf_id>", methods=["DELETE"])
@jwt_required()
def delete_turf(turf_id):
    identity, err = _require_owner_or_admin()
    if err:
        return err
    turf = Turf.query.get_or_404(turf_id)
    if turf.owner_id != identity["id"] and identity["role"] != "admin":
        return jsonify({"error": "Not your turf"}), 403

    db.session.delete(turf)
    db.session.commit()
    return jsonify({"message": "Turf deleted"}), 200
