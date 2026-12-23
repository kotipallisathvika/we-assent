"""Backend Entrypoint for We Assent Studio (Flask WSGI Server).

Allows running the backend service directly:
    python -m backend.main
"""

import sys
from backend.api.main import app
from backend.config import HOST, PORT

if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError:
        pass


def run_server(host: str = HOST, port: int = PORT, debug: bool = True):
    """Starts the Flask WSGI development server."""
    print("\n" + "=" * 70)
    print(f"  🚀 We Assent Flask Backend running at http://{host}:{port}")
    print(f"  🌐 Health Check: http://{host}:{port}/api/health")
    print(f"  📂 Demo Samples: http://{host}:{port}/api/samples")
    print("=" * 70 + "\n")
    app.run(host=host, port=port, debug=debug)


if __name__ == "__main__":
    run_server()
