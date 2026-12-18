
from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from app.extensions import db
from app.models.job import Job


dashboard_bp = Blueprint(
    "dashboard",
    __name__,
    url_prefix="/dashboard"
)


@dashboard_bp.route("/stats", methods=["GET"])
@jwt_required()
def get_dashboard_stats():

    # Get authenticated user ID
    user_id = int(get_jwt_identity())

    # Get total applications
    total_applications = Job.query.filter_by(
        user_id=user_id
    ).count()

    # Get application counts grouped by status
    status_results = (
        db.session.query(
            Job.status,
            db.func.count(Job.id)
        )
        .filter(Job.user_id == user_id)
        .group_by(Job.status)
        .all()
    )

    # Initialize status counts
    status_counts = {
        "Applied": 0,
        "Interview": 0,
        "Offer": 0,
        "Rejected": 0,
        "Withdrawn": 0
    }

    # Fill actual counts
    for status, count in status_results:

        if status in status_counts:
            status_counts[status] = count

    # Calculate percentages
    def calculate_rate(count):

        if total_applications == 0:
            return 0

        return round(
            (count / total_applications) * 100,
            2
        )

    interview_rate = calculate_rate(
        status_counts["Interview"]
    )

    offer_rate = calculate_rate(
        status_counts["Offer"]
    )

    rejection_rate = calculate_rate(
        status_counts["Rejected"]
    )

    # Response
    return jsonify({

        "success": True,

        "dashboard": {

            "total_applications": total_applications,

            "status_breakdown": status_counts,

            "performance": {

                "interview_rate": interview_rate,

                "offer_rate": offer_rate,

                "rejection_rate": rejection_rate

            }

        }

    }), 200
