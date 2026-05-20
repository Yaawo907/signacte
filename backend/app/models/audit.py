import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from ..database import Base


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    act_id = Column(UUID(as_uuid=True), ForeignKey("acts.id"), nullable=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    action = Column(String(100), nullable=False)
    # IP source
    ip_address = Column(String(45), nullable=True)
    user_agent = Column(String(500), nullable=True)
    # Données contextuelles (avant/après état, etc.)
    event_data = Column(JSON, nullable=True)
    # Hash de l'entrée précédente pour chaînage d'intégrité
    previous_hash = Column(String(64), nullable=True)
    # Hash de cette entrée (SHA-256 de tout le contenu)
    entry_hash = Column(String(64), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    act = relationship("Act", back_populates="audit_logs")
    user = relationship("User", back_populates="audit_logs")
