"""Document history and PostgreSQL persistence endpoints."""

from flask import Blueprint, jsonify, request
from backend.db.database import get_db_session, is_db_connected
from backend.db.repository import delete_document, get_document, list_documents

bp = Blueprint("documents", __name__)


@bp.route("", methods=["GET"])
@bp.route("/", methods=["GET"])
def get_documents_history():
    """Retrieves list of previously processed documents saved in PostgreSQL."""
    if not is_db_connected():
        return jsonify([])

    limit = request.args.get("limit", default=50, type=int)
    offset = request.args.get("offset", default=0, type=int)
    search = request.args.get("search", default=None, type=str)

    with get_db_session() as db:
        if not db:
            return jsonify([])
        records = list_documents(db, limit=limit, offset=offset, search=search)
        return jsonify([rec.to_dict() for rec in records])


@bp.route("/<int:doc_id>", methods=["GET"])
def get_document_by_id(doc_id: int):
    """Fetches a specific document by its database ID."""
    if not is_db_connected():
        return jsonify({"detail": "PostgreSQL database is not connected."}), 503

    with get_db_session() as db:
        if not db:
            return jsonify({"detail": "PostgreSQL database is not connected."}), 503
        record = get_document(db, doc_id)
        if not record:
            return jsonify({"detail": f"Document #{doc_id} not found."}), 404
        return jsonify(record.to_dict())


@bp.route("/<int:doc_id>", methods=["DELETE"])
def remove_document(doc_id: int):
    """Deletes a saved document from PostgreSQL."""
    if not is_db_connected():
        return jsonify({"detail": "PostgreSQL database is not connected."}), 503

    with get_db_session() as db:
        if not db:
            return jsonify({"detail": "PostgreSQL database is not connected."}), 503
        success = delete_document(db, doc_id)
        if not success:
            return jsonify({"detail": f"Document #{doc_id} not found or could not be deleted."}), 404
        return jsonify({"status": "success", "message": f"Document #{doc_id} deleted successfully."})
