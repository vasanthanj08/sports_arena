from db import db
from datetime import datetime


class Booking(db.Model):
    __tablename__ = "bookings"

    id = db.Column(db.Integer, primary_key=True)
    booking_ref = db.Column(db.String(20), unique=True, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    turf_id = db.Column(db.Integer, db.ForeignKey("turfs.id"), nullable=False)
    slot_id = db.Column(db.Integer, db.ForeignKey("slots.id"), nullable=False)
    booking_date = db.Column(db.Date, nullable=False)          # Which day
    amount = db.Column(db.Float, nullable=False)
    # status: 'pending' | 'confirmed' | 'cancelled' | 'completed'
    status = db.Column(db.String(20), default="confirmed")
    payment_method = db.Column(db.String(40), default="wallet")  # wallet | upi | card | cash
    qr_code = db.Column(db.String(256), nullable=True)           # Base64 / URL of QR
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self, include_details=False):
        data = {
            "id": self.id,
            "booking_ref": self.booking_ref,
            "user_id": self.user_id,
            "turf_id": self.turf_id,
            "slot_id": self.slot_id,
            "booking_date": self.booking_date.isoformat(),
            "amount": self.amount,
            "status": self.status,
            "payment_method": self.payment_method,
            "created_at": self.created_at.isoformat(),
        }
        if include_details:
            if self.turf:
                data["turf"] = {
                    "name": self.turf.name,
                    "location": self.turf.location,
                    "sport": self.turf.sport,
                    "image_url": self.turf.image_url,
                }
            if self.slot:
                data["slot"] = {
                    "time_label": self.slot.time_label,
                    "price": self.slot.price,
                }
            if self.user:
                data["user"] = {
                    "name": self.user.name,
                    "email": self.user.email,
                }
        return data
