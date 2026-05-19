import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, ForeignKey, Integer, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from ..database import Base


class Document(Base):
    __tablename__ = "documents"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    act_id = Column(UUID(as_uuid=True), ForeignKey("acts.id"), nullable=False)
    filename_original = Column(String(255), nullable=False)
    # Nom du fichier chiffré sur disque
    filename_stored = Column(String(255), nullable=False)
    content_type = Column(String(100), nullable=False)
    size_bytes = Column(Integer, nullable=False)
    # Hash SHA-256 du fichier original (avant chiffrement)
    sha256_hash = Column(String(64), nullable=False)
    # IV AES-GCM (96 bits = 12 bytes, hex)
    encryption_iv = Column(String(24), nullable=False)
    # Tag d'authentification GCM (128 bits = 16 bytes, hex)
    encryption_tag = Column(String(32), nullable=False)
    is_main = Column(Boolean, default=False)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    act = relationship("Act", back_populates="documents")
