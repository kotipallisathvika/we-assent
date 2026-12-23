"""Flask Blueprint route handlers for We Assent."""

from backend.api.routes import (
    documents,
    export,
    health,
    legal,
    process,
    samples,
    translate,
)

__all__ = [
    "documents",
    "export",
    "health",
    "legal",
    "process",
    "samples",
    "translate",
]
