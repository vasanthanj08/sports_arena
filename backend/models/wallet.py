from db import db
from datetime import datetime


class Review(db.Model):
    __tablename__ = "reviews"

    id = db.Column(db.Integer, primary_key=True)
    turf_id = db.Column(db.Integer, db.ForeignKey("turfs.id"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    booking_id = db.Column(db.Integer, db.ForeignKey("bookings.id"), nullable=True)
    rating = db.Column(db.Integer, nullable=False)   # 1 – 5
    comment = db.Column(db.Text, nullable=True)
    owner_reply = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "turf_id": self.turf_id,
            "user_id": self.user_id,
            "booking_id": self.booking_id,
            "rating": self.rating,
            "comment": self.comment,
            "owner_reply": self.owner_reply,
            "created_at": self.created_at.isoformat(),
            "reviewer_name": self.reviewer.name if self.reviewer else "Anonymous",
        }


class Wallet(db.Model):
    __tablename__ = "wallets"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), unique=True, nullable=False)
    balance = db.Column(db.Float, default=0.0)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    transactions = db.relationship("Transaction", backref="wallet", lazy=True)

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "balance": round(self.balance, 2),
            "updated_at": self.updated_at.isoformat(),
        }


class Transaction(db.Model):
    __tablename__ = "transactions"

    id = db.Column(db.Integer, primary_key=True)
    wallet_id = db.Column(db.Integer, db.ForeignKey("wallets.id"), nullable=False)
    # type: 'credit' | 'debit'
    type = db.Column(db.String(10), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    description = db.Column(db.String(256), nullable=True)
    # method: 'wallet' | 'upi' | 'card' | 'cash'
    method = db.Column(db.String(40), default="wallet")
    reference_id = db.Column(db.String(60), nullable=True)   # booking_ref or topup ref
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            "id": self.id,
            "wallet_id": self.wallet_id,
            "type": self.type,
            "amount": round(self.amount, 2),
            "description": self.description,
            "method": self.method,
            "reference_id": self.reference_id,
            "created_at": self.created_at.isoformat(),
        }
