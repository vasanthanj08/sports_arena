from db import db
from datetime import datetime


class Turf(db.Model):
    __tablename__ = "turfs"

    id = db.Column(db.Integer, primary_key=True)
    owner_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    name = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text, nullable=True)
    location = db.Column(db.String(256), nullable=False)
    city = db.Column(db.String(80), nullable=False, default="Chennai")
    # Latitude/longitude for map
    latitude = db.Column(db.Float, nullable=True)
    longitude = db.Column(db.Float, nullable=True)
    sport = db.Column(db.String(60), nullable=False)   # Football, Cricket, Badminton, Tennis
    capacity = db.Column(db.Integer, default=10)
    price_per_hour = db.Column(db.Float, nullable=False, default=50.0)
    image_url = db.Column(db.String(256), nullable=True)
    # status: 'active' | 'maintenance' | 'inactive'
    status = db.Column(db.String(20), default="active")
    rating = db.Column(db.Float, default=0.0)
    total_reviews = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    slots = db.relationship("Slot", backref="turf", lazy=True, cascade="all, delete-orphan")
    bookings = db.relationship("Booking", backref="turf", lazy=True)
    reviews = db.relationship("Review", backref="turf", lazy=True)

    def to_dict(self, include_owner=False):
        data = {
            "id": self.id,
            "owner_id": self.owner_id,
            "name": self.name,
            "description": self.description,
            "location": self.location,
            "city": self.city,
            "latitude": self.latitude,
            "longitude": self.longitude,
            "sport": self.sport,
            "capacity": self.capacity,
            "price_per_hour": self.price_per_hour,
            "image_url": self.image_url,
            "status": self.status,
            "rating": round(self.rating, 1),
            "total_reviews": self.total_reviews,
            "created_at": self.created_at.isoformat(),
        }
        if include_owner and self.owner:
            data["owner"] = {"id": self.owner.id, "name": self.owner.name}
        return data
