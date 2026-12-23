"""Health check and system capabilities endpoint."""

from flask import Blueprint, jsonify
from backend.config import SUPPORTED_ALL_EXTENSIONS, USE_GPU
from backend.db.database import is_db_connected
from backend.services.sarvam_service import SARVAM_SDK_AVAILABLE, SarvamService

bp = Blueprint("health", __name__)


@bp.route("", methods=["GET"])
@bp.route("/", methods=["GET"])
def get_health_status():
    """Returns current server status, hardware acceleration, AI capabilities, and database connectivity."""
    sarvam_svc = SarvamService()
    return jsonify({
        "status": "healthy",
        "gpu_available": bool(USE_GPU),
        "sarvam_sdk_installed": bool(SARVAM_SDK_AVAILABLE),
        "sarvam_configured": bool(sarvam_svc.is_available()),
        "postgres_connected": bool(is_db_connected()),
        "supported_extensions": sorted(list(SUPPORTED_ALL_EXTENSIONS)),
        "version": "2.0.0",
    })
