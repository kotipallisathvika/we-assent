"""Main Flask Application Entrypoint for We Assent Studio."""

from pathlib import Path
from flask import Flask, jsonify, request, send_file
from flask_cors import CORS

from backend.api.routes import (
    documents,
    export,
    health,
    legal,
    process,
    samples,
    translate,
)
from backend.db.database import init_db

# Root project paths
BASE_DIR = Path(__file__).resolve().parent.parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"
FRONTEND_DIST = FRONTEND_DIR / "dist"
ASSETS_DIST = FRONTEND_DIST / "assets"


def create_app() -> Flask:
    """Creates and configures the Flask application."""
    app = Flask(
        __name__,
        static_folder=str(ASSETS_DIST) if ASSETS_DIST.exists() else None,
        static_url_path="/assets",
    )

    # 1. Enable Cross-Origin Resource Sharing (CORS) for Vite / React development & production
    CORS(app, resources={r"/*": {"origins": "*"}})

    # 2. Register API Route Blueprints
    app.register_blueprint(health.bp, url_prefix="/api/health")
    app.register_blueprint(process.bp, url_prefix="/api/process")
    app.register_blueprint(documents.bp, url_prefix="/api/documents")
    app.register_blueprint(translate.bp, url_prefix="/api/translate")
    app.register_blueprint(legal.bp, url_prefix="/api/legal")
    app.register_blueprint(export.bp, url_prefix="/api/export")
    app.register_blueprint(samples.bp, url_prefix="/api/samples")

    # 3. Initialize database tables
    init_db()

    # 4. Global Error Handlers (Standardized JSON responses for API routes)
    @app.errorhandler(404)
    def handle_not_found(error):
        if request.path.startswith("/api"):
            return jsonify({
                "status": "error",
                "code": 404,
                "detail": f"API endpoint '{request.path}' not found.",
            }), 404

        index_file = FRONTEND_DIST / "index.html"
        if index_file.exists():
            return send_file(str(index_file))
        return jsonify({
            "message": "We Assent Flask Backend is running!",
            "status": "online",
            "api_health": "/api/health",
        }), 200

    @app.errorhandler(500)
    def handle_internal_error(error):
        return jsonify({
            "status": "error",
            "code": 500,
            "detail": "Internal server error occurred.",
        }), 500

    # 5. SPA Fallback Route for React Frontend
    @app.route("/", defaults={"path": ""})
    @app.route("/<path:path>")
    def serve_spa(path: str):
        if path.startswith("api/") or path == "api":
            return jsonify({"detail": f"API endpoint '/{path}' not found."}), 404

        target = FRONTEND_DIST / path
        if path and target.exists() and target.is_file():
            return send_file(str(target))

        index_file = FRONTEND_DIST / "index.html"
        if index_file.exists():
            return send_file(str(index_file))

        return jsonify({
            "message": "We Assent Flask Backend is running!",
            "status": "online",
            "api_health": "/api/health",
            "frontend": "Run 'npm run dev' inside 'frontend/' or 'npm run build' to generate the React app",
        })

    return app


app = create_app()

if __name__ == "__main__":
    from backend.config import HOST, PORT
    app.run(host=HOST, port=PORT, debug=True)
