from app.extensions import db
from datetime import datetime

class Job(db.Model):

    __tablename__ = "jobs"

    id = db.Column(db.Integer, primary_key=True)

    company = db.Column(
        db.String(100),
        nullable=False
    )

    position = db.Column(
        db.String(100),
        nullable=False
    )

    status = db.Column(
        db.String(30),
        default="Applied"
    )

    location = db.Column(
        db.String(100)
    )

    salary = db.Column(
        db.Integer
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow
    )
    user_id = db.Column(
    db.Integer,
    db.ForeignKey("users.id"),
    nullable=False
)
    user = db.relationship(
    "User",
    backref="jobs"
)

    def to_dict(self):

        return {
            "id": self.id,
            "company": self.company,
            "position": self.position,
            "status": self.status,
            "location": self.location,
            "salary": self.salary,
            "created_at": self.created_at.isoformat()
        }