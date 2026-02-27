from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token
from db import db
from models.user import User
from models.wallet import Wallet

auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


@auth_bp.route("/register", methods=["POST"])
def register():
    """
    Register a new user.
    Body: { name, email, password, mobile?, role? }
    """
    data = request.get_json()
    if not data:
        return jsonify({"error": "No JSON body provided"}), 400

    name = data.get("name", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")
    mobile = data.get("mobile", "")
    role = data.get("role", "player")   # player | owner | admin

    if not name or not email or not password:
        return jsonify({"error": "name, email, and password are required"}), 400

    if role not in ("player", "owner", "admin"):
        return jsonify({"error": "Invalid role. Choose: player, owner, admin"}), 400

    if User.query.filter_by(email=email).first():
        return jsonify({"error": "Email already registered"}), 409

    user = User(name=name, email=email, mobile=mobile, role=role)
    user.set_password(password)
    db.session.add(user)
    db.session.flush()   # Get user.id before commit

    # Create wallet for every user
    wallet = Wallet(user_id=user.id, balance=0.0)
    db.session.add(wallet)
    db.session.commit()

    token = create_access_token(identity={"id": user.id, "role": user.role})
    return jsonify({"message": "Registered successfully", "token": token, "user": user.to_dict()}), 201


@auth_bp.route("/login", methods=["POST"])
def login():
    """
    Login with email + password. Returns JWT.
    Body: { email, password }
    """
    data = request.get_json()
    if not data:
        return jsonify({"error": "No JSON body provided"}), 400

    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    user = User.query.filter_by(email=email).first()
    if not user or not user.check_password(password):
        return jsonify({"error": "Invalid email or password"}), 401

    if not user.is_active:
        return jsonify({"error": "Account has been disabled. Contact support."}), 403

    token = create_access_token(identity={"id": user.id, "role": user.role})
    return jsonify({"message": "Login successful", "token": token, "user": user.to_dict()}), 200


@auth_bp.route("/logout", methods=["POST"])
def logout():
    # JWT is stateless — client simply discards the token.
    return jsonify({"message": "Logged out successfully"}), 200
