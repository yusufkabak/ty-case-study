import logging
from dataclasses import dataclass
from flask import jsonify
from pydantic import ValidationError

log = logging.getLogger("app.errors")

@dataclass
class ApiError(Exception):
    status_code: int
    code: str
    message: str

def register_error_handlers(app):
    @app.errorhandler(ApiError)
    def handle_api_error(e: ApiError):
        log.warning("ApiError: %s (%s)", e.message, e.code)
        return jsonify({"error": {"code": e.code, "message": e.message}}), e.status_code

    @app.errorhandler(ValidationError)
    def handle_validation_error(e: ValidationError):
        log.warning("ValidationError: %s", str(e))
        return jsonify({"error": {"code": "VALIDATION_ERROR", "message": str(e)}}), 400

    @app.errorhandler(404)
    def handle_404(_):
        return jsonify({"error": {"code": "NOT_FOUND", "message": "Not found"}}), 404

    @app.errorhandler(Exception)
    def handle_unexpected(e: Exception):
        log.exception("Unexpected error occurred")
        # Prod’da stack trace döndürme
        return jsonify({"error": {"code": "INTERNAL_ERROR", "message": "Unexpected error"}}), 500
