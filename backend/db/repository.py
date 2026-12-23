"""Database repository for document CRUD operations."""

import logging
from typing import Any, Dict, List, Optional
from sqlalchemy.orm import Session
from backend.db.models import DocumentRecord

logger = logging.getLogger(__name__)


def save_document(db: Optional[Session], data: Dict[str, Any]) -> Optional[DocumentRecord]:
    """Persists a processed document extraction into PostgreSQL."""
    if not db:
        return None

    try:
        translation_info = data.get("translation") or {}
        translated_text = translation_info.get("translated_text", "")
        engine_used = translation_info.get("engine_used", "")

        record = DocumentRecord(
            file_name=data.get("file_name", "Untitled Document"),
            file_type=data.get("file_type", ""),
            document_mode=data.get("document_mode", ""),
            total_pages=data.get("total_pages", 1),
            processing_time_seconds=float(data.get("processing_time_seconds", 0.0)),
            hardware_accelerated=bool(data.get("hardware_accelerated", False)),
            full_text=data.get("full_text", ""),
            translated_text=translated_text,
            engine_used=engine_used,
            is_legal_agreement=bool(data.get("is_legal_agreement", False)),
            legal_analysis=data.get("legal_analysis"),
            unclear_words=data.get("unclear_words", []),
            txt_path=data.get("txt_path"),
            json_path=data.get("json_path"),
        )
        db.add(record)
        db.commit()
        db.refresh(record)
        logger.info(f"[Database] Saved document #{record.id} ('{record.file_name}') to PostgreSQL.")
        return record
    except Exception as e:
        db.rollback()
        logger.exception(f"[Database] Failed to save document to PostgreSQL: {e}")
        return None


def get_document(db: Optional[Session], doc_id: int) -> Optional[DocumentRecord]:
    """Fetches a single document record by ID."""
    if not db:
        return None
    return db.query(DocumentRecord).filter(DocumentRecord.id == doc_id).first()


def list_documents(
    db: Optional[Session], limit: int = 50, offset: int = 0, search: Optional[str] = None
) -> List[DocumentRecord]:
    """Lists saved documents ordered by most recently created."""
    if not db:
        return []

    query = db.query(DocumentRecord)
    if search:
        pattern = f"%{search}%"
        query = query.filter(
            (DocumentRecord.file_name.ilike(pattern))
            | (DocumentRecord.full_text.ilike(pattern))
            | (DocumentRecord.translated_text.ilike(pattern))
        )
    return query.order_by(DocumentRecord.created_at.desc()).offset(offset).limit(limit).all()


def delete_document(db: Optional[Session], doc_id: int) -> bool:
    """Deletes a document record by ID."""
    if not db:
        return False

    record = db.query(DocumentRecord).filter(DocumentRecord.id == doc_id).first()
    if not record:
        return False

    try:
        db.delete(record)
        db.commit()
        logger.info(f"[Database] Deleted document #{doc_id} from PostgreSQL.")
        return True
    except Exception as e:
        db.rollback()
        logger.exception(f"[Database] Failed to delete document #{doc_id}: {e}")
        return False
