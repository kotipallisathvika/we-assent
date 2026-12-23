"""SQLAlchemy ORM Data Models for We Assent."""

from datetime import datetime, timezone
from sqlalchemy import Boolean, Column, DateTime, Float, Integer, JSON, String, Text, func
from backend.db.database import Base


class DocumentRecord(Base):
    """Stores processed document extractions, translations, and legal contracts."""

    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    file_name = Column(String(255), nullable=False, index=True)
    file_type = Column(String(50), nullable=True)
    document_mode = Column(String(50), nullable=True)
    total_pages = Column(Integer, default=1)
    processing_time_seconds = Column(Float, default=0.0)
    hardware_accelerated = Column(Boolean, default=False)

    # Content
    full_text = Column(Text, nullable=True)  # Telugu extracted text
    translated_text = Column(Text, nullable=True)  # English translation
    engine_used = Column(String(100), nullable=True)

    # Legal Agreement Intelligence
    is_legal_agreement = Column(Boolean, default=False, index=True)
    legal_analysis = Column(JSON, nullable=True)
    unclear_words = Column(JSON, nullable=True)

    # File System Artifact Paths (if saved)
    txt_path = Column(String(512), nullable=True)
    json_path = Column(String(512), nullable=True)

    # Timestamps
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), server_default=func.now(), index=True)
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    def to_dict(self):
        """Converts database model to JSON serializable dictionary."""
        return {
            "id": self.id,
            "file_name": self.file_name,
            "file_type": self.file_type,
            "document_mode": self.document_mode,
            "total_pages": self.total_pages,
            "processing_time_seconds": self.processing_time_seconds,
            "hardware_accelerated": self.hardware_accelerated,
            "full_text": self.full_text,
            "translation": {
                "translated_text": self.translated_text or "",
                "engine_used": self.engine_used or "",
            } if self.translated_text else None,
            "is_legal_agreement": self.is_legal_agreement,
            "legal_analysis": self.legal_analysis,
            "unclear_words": self.unclear_words or [],
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
