import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, Enum as SAEnum, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import enum
from ..database import Base


class ActStatus(str, enum.Enum):
    brouillon = "brouillon"
    en_attente = "en_attente"
    signifie = "signifie"
    refuse = "refuse"
    expire = "expire"


class ActType(str, enum.Enum):
    commandement_payer = "commandement_payer"
    assignation = "assignation"
    saisie = "saisie"
    signification_jugement = "signification_jugement"
    mise_en_demeure = "mise_en_demeure"
    autre = "autre"


class Act(Base):
    __tablename__ = "acts"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    reference = Column(String(100), unique=True, nullable=False, index=True)
    type = Column(SAEnum(ActType), nullable=False)
    status = Column(SAEnum(ActStatus), nullable=False, default=ActStatus.brouillon)
    subject = Column(String(500), nullable=False)
    description = Column(Text, nullable=True)

    # Parties
    huissier_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    partie_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)

    # Hash d'intégrité de l'ensemble acte + documents
    integrity_hash = Column(String(64), nullable=True)

    # Horodatage de signification
    signified_at = Column(DateTime, nullable=True)
    expires_at = Column(DateTime, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    huissier = relationship("User", foreign_keys=[huissier_id], back_populates="acts_as_huissier")
    partie = relationship("User", foreign_keys=[partie_id], back_populates="acts_as_partie")
    documents = relationship("Document", back_populates="act", cascade="all, delete-orphan")
    blockchain_anchor = relationship("BlockchainAnchor", back_populates="act", uselist=False)
    audit_logs = relationship("AuditLog", back_populates="act")
