from flask import Blueprint, Flask, abort, jsonify
from pydantic import ValidationError
from werkzeug.exceptions import HTTPException

from project.services.program import CinemaNotFoundError, UpstreamError

bff_bp = Blueprint("bff", __name__, url_prefix="/bff")

_UNPROCESSABLE_MESSAGE = (
    "The request was well-formed but was unable to be followed due to semantic errors."
)


def _error_response(name: str, message: str, code: int):
    from project.presentation.bff.schemas import ErrorResponse

    payload = ErrorResponse(name=name, message=message).model_dump(mode="json")
    return jsonify(payload), code


@bff_bp.errorhandler(ValidationError)
def _handle_validation_error(err: ValidationError):
    from project.presentation.bff.schemas import FieldError, ValidationErrorResponse

    errors = [
        FieldError(loc=[str(part) for part in e["loc"]], msg=e["msg"])
        for e in err.errors()
    ]
    payload = ValidationErrorResponse(
        name="Unprocessable Entity",
        message=_UNPROCESSABLE_MESSAGE,
        errors=errors,
    )
    return jsonify(payload.model_dump(mode="json")), 422


@bff_bp.errorhandler(CinemaNotFoundError)
def _handle_cinema_not_found(err: CinemaNotFoundError):
    return _error_response("Not Found", str(err), 404)


@bff_bp.errorhandler(UpstreamError)
def _handle_upstream_error(err: UpstreamError):
    return _error_response("Bad Gateway", str(err), 502)


@bff_bp.errorhandler(HTTPException)
def _handle_http_exception(err: HTTPException):
    return _error_response(err.name, err.description or "", err.code or 500)


# The route modules register themselves on `bff_bp` when imported.
from project.presentation.bff import program  # noqa: E402, F401


@bff_bp.route("/<path:path>")
def _not_found(path: str):
    # Blueprint error handlers do not see routing 404s; this keeps them JSON.
    abort(404)


def init_bff(app: Flask):
    """Initialize the BFF channel: view-shaped JSON for the Vue frontend."""
    app.register_blueprint(bff_bp)
