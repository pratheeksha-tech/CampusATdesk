from datetime import datetime
from models import db

class Application(db.Model):
    __tablename__ = 'applications'
    id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(db.Integer, db.ForeignKey('jobs.id'), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    resume_path = db.Column(db.String(200), nullable=False)
    status = db.Column(db.String(50), default='Applied') # Applied / Withdrawn / Accepted / Rejected
    applied_at = db.Column(db.DateTime, default=datetime.utcnow)
