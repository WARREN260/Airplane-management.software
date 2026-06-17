"""Error handlers for the AeroX web application."""

from __future__ import annotations

from flask import Blueprint, jsonify, render_template, request

errors_bp = Blueprint("errors", __name__)


def _wants_json() -> bool:
    return (
        request.accept_mimetypes.best_match(["application/json", "text/html"])
        == "application/json"
    )


@errors_bp.app_errorhandler(400)
def bad_request(error):
    if _wants_json():
        return jsonify({"error": "Bad request", "message": str(error)}), 400
    return render_template("errors/400.html", error=error), 400


@errors_bp.app_errorhandler(401)
def unauthorized(error):
    if _wants_json():
        return jsonify({"error": "Unauthorized", "message": "Please log in"}), 401
    return render_template("errors/401.html", error=error), 401


@errors_bp.app_errorhandler(403)
def forbidden(error):
    if _wants_json():
        return jsonify({"error": "Forbidden", "message": "Access denied"}), 403
    return render_template("errors/403.html", error=error), 403


@errors_bp.app_errorhandler(404)
def not_found(error):
    if _wants_json():
        return jsonify({"error": "Not found", "message": "Resource not found"}), 404
    return render_template("errors/404.html", error=error), 404


@errors_bp.app_errorhandler(500)
def internal_error(error):
    if _wants_json():
        return jsonify({"error": "Internal server error", "message": "Something went wrong"}), 500
    return render_template("errors/500.html", error=error), 500
