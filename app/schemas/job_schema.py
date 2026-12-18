
from marshmallow import Schema, fields, validate, RAISE


class JobSchema(Schema):

    company = fields.String(
        required=True,
        validate=validate.Length(min=1, max=120)
    )

    position = fields.String(
        required=True,
        validate=validate.Length(min=1, max=120)
    )

    status = fields.String(
        load_default="Applied",
        validate=validate.OneOf([
            "Applied",
            "Interview",
            "Rejected",
            "Offer",
            "Withdrawn"
        ])
    )

    location = fields.String(
        allow_none=True,
        validate=validate.Length(max=120)
    )

    salary = fields.Float(
        allow_none=True,
        validate=validate.Range(min=0)
    )

    class Meta:
        unknown = RAISE


job_schema = JobSchema()
