from datetime import datetime

from extensions import db


class DiagramRecord(db.Model):
    """Stores each ER generation task for history and result review."""

    __tablename__ = "diagram_records"

    id = db.Column(db.Integer, primary_key=True)
    input_type = db.Column(db.String(20), nullable=False)
    input_code = db.Column(db.Text, nullable=False)
    er_json = db.Column(db.Text, nullable=False)
    image_path = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)


class ReviewRecord(db.Model):
    """Stores each code review task separately from ER generation records."""

    __tablename__ = "review_records"

    id = db.Column(db.Integer, primary_key=True)
    input_type = db.Column(db.String(20), nullable=False)
    input_code = db.Column(db.Text, nullable=False)
    review_json = db.Column(db.Text, nullable=False)
    corrected_code = db.Column(db.Text, nullable=False, default="")
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
