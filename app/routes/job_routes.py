
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from marshmallow import ValidationError

from app.extensions import db
from app.models.job import Job
from app.schemas.job_schema import job_schema


job_bp = Blueprint("jobs", __name__)


# CREATE JOB
@job_bp.route("/jobs", methods=["POST"])
@jwt_required()
def create_job():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Valid JSON body required"}), 400

    try:
        validated_data = job_schema.load(data)

    except ValidationError as err:
        return jsonify({"errors": err.messages}), 400

    user_id = int(get_jwt_identity())

    validated_data["company"] = validated_data["company"].strip()
    validated_data["position"] = validated_data["position"].strip()

    job = Job(
        **validated_data,
        user_id=user_id
    )

    try:
        db.session.add(job)
        db.session.commit()

    except Exception:
        db.session.rollback()
        return jsonify({"error": "Unable to create job"}), 500

    return jsonify({
        "message": "Job created successfully",
        "job": job.to_dict()
    }), 201


# GET ALL JOBS WITH SEARCH, FILTERING, SORTING AND PAGINATION
@job_bp.route("/jobs", methods=["GET"])
@jwt_required()
def get_jobs():

    user_id = int(get_jwt_identity())

    # 1. Get query parameters
    search = request.args.get("search", "").strip()
    status = request.args.get("status", "").strip()

    page = request.args.get("page", default=1, type=int)
    per_page = request.args.get("per_page", default=10, type=int)

    sort_by = request.args.get("sort_by", "created_at")
    order = request.args.get("order", "desc").lower()

    # 2. Validate pagination
    if page is None or page < 1:
        return jsonify({
            "error": "Page must be a positive integer"
        }), 400

    if per_page is None or per_page < 1 or per_page > 100:
        return jsonify({
            "error": "per_page must be between 1 and 100"
        }), 400

    # 3. Validate sorting
    allowed_sort_fields = [
        "created_at",
        "company",
        "position",
        "salary",
        "status"
    ]

    if sort_by not in allowed_sort_fields:
        return jsonify({
            "error": "Invalid sort field",
            "allowed_fields": allowed_sort_fields
        }), 400

    if order not in ["asc", "desc"]:
        return jsonify({
            "error": "Order must be asc or desc"
        }), 400

    # 4. Validate status
    allowed_statuses = [
        "Applied",
        "Interview",
        "Rejected",
        "Offer",
        "Withdrawn"
    ]

    if status and status not in allowed_statuses:
        return jsonify({
            "error": "Invalid status",
            "allowed_statuses": allowed_statuses
        }), 400

    # 5. Base query - only current user's jobs
    query = Job.query.filter_by(user_id=user_id)

    # 6. Company search
    if search:
        query = query.filter(
            Job.company.ilike(f"%{search}%")
        )

    # 7. Status filtering
    if status:
        query = query.filter_by(status=status)

    # 8. Sorting
    sort_column = getattr(Job, sort_by)

    if order == "asc":
        query = query.order_by(sort_column.asc())
    else:
        query = query.order_by(sort_column.desc())

    # 9. Pagination
    pagination = query.paginate(
        page=page,
        per_page=per_page,
        error_out=False
    )

    jobs = pagination.items

    # 10. Response
    return jsonify({

        "success": True,

        "data": [
            job.to_dict() for job in jobs
        ],

        "pagination": {
            "current_page": pagination.page,
            "per_page": pagination.per_page,
            "total_items": pagination.total,
            "total_pages": pagination.pages,
            "has_next": pagination.has_next,
            "has_prev": pagination.has_prev
        }

    }), 200


# GET SINGLE JOB
@job_bp.route("/jobs/<int:job_id>", methods=["GET"])
@jwt_required()
def get_job(job_id):

    user_id = int(get_jwt_identity())

    job = Job.query.filter_by(
        id=job_id,
        user_id=user_id
    ).first()

    if not job:
        return jsonify({"error": "Job not found"}), 404

    return jsonify(job.to_dict()), 200


# UPDATE JOB
@job_bp.route("/jobs/<int:job_id>", methods=["PUT"])
@jwt_required()
def update_job(job_id):

    user_id = int(get_jwt_identity())

    job = Job.query.filter_by(
        id=job_id,
        user_id=user_id
    ).first()

    if not job:
        return jsonify({"error": "Job not found"}), 404

    data = request.get_json(silent=True)

    if not isinstance(data, dict) or not data:
        return jsonify({"error": "Valid JSON body required"}), 400

    try:
        validated_data = job_schema.load(
            data,
            partial=True
        )

    except ValidationError as err:
        return jsonify({"errors": err.messages}), 400

    for field in ["company", "position"]:
        if field in validated_data:
            validated_data[field] = validated_data[field].strip()

    for field, value in validated_data.items():
        setattr(job, field, value)

    try:
        db.session.commit()

    except Exception:
        db.session.rollback()
        return jsonify({"error": "Failed to update job"}), 500

    return jsonify({
        "message": "Job updated successfully",
        "job": job.to_dict()
    }), 200


# DELETE JOB
@job_bp.route("/jobs/<int:job_id>", methods=["DELETE"])
@jwt_required()
def delete_job(job_id):

    user_id = int(get_jwt_identity())

    job = Job.query.filter_by(
        id=job_id,
        user_id=user_id
    ).first()

    if not job:
        return jsonify({"error": "Job not found"}), 404

    try:
        db.session.delete(job)
        db.session.commit()

    except Exception:
        db.session.rollback()
        return jsonify({"error": "Failed to delete job"}), 500

    return jsonify({
        "message": "Job deleted successfully"
    }), 200