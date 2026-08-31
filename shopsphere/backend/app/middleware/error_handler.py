from flask import jsonify
from marshmallow import ValidationError as MarshmallowValidationError

from app.utils.exceptions import AppError


def register_error_handlers(app):
    @app.errorhandler(AppError)
    def handle_app_error(err):
        return jsonify(
            {"success": False, "message": err.message, "data": None, "errors": err.errors}
        ), err.status_code

    @app.errorhandler(MarshmallowValidationError)
    def handle_marshmallow_error(err):
        return jsonify(
            {"success": False, "message": "Invalid request data.", "data": None, "errors": err.messages}
        ), 400

    @app.errorhandler(404)
    def handle_404(err):
        return jsonify(
            {"success": False, "message": "The requested endpoint does not exist.", "data": None, "errors": None}
        ), 404

    @app.errorhandler(405)
    def handle_405(err):
        return jsonify(
            {"success": False, "message": "Method not allowed on this endpoint.", "data": None, "errors": None}
        ), 405

    @app.errorhandler(500)
    def handle_500(err):
        app.logger.exception("Unhandled server error")
        return jsonify(
            {"success": False, "message": "Internal server error.", "data": None, "errors": None}
        ), 500
