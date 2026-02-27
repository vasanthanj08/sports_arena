from db import db
from datetime import datetime


class Slot(db.Model):
    __tablename__ = "slots"

    id = db.Column(db.Integer, primary_key=True)
    turf_id = db.Column(db.Integer, db.ForeignKey("turfs.id"), nullable=False)
    # e.g. "06:00 AM", "07:00 PM"
    time_label = db.Column(db.String(20), nullable=False)
    # 24-hr hour integer for easy sorting (6, 7, 18, 19 ...)
    hour = db.Column(db.Integer, nullable=False)
    price = db.Column(db.Float, nullable=False, default=50.0)
    is_peak = db.Column(db.Boolean, default=False)
    is_available = db.Column(db.Boolean, default=True)
    # bookings reference this slot by turf + date + slot_id
    bookings = db.relationship("Booking", backref="slot", lazy=True)

    def to_dict(self):
        return {
            "id": self.id,
            "turf_id": self.turf_id,
            "time_label": self.time_label,
            "hour": self.hour,
            "price": self.price,
            "is_peak": self.is_peak,
            "is_available": self.is_available,
        }
