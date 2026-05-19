import uuid
from datetime import datetime
from sqlalchemy import Column, String, Boolean, DateTime, Enum as SAEnum
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import enum
from ..database import Base


class UserRole(str, enum.Enum):
    huissier = "huissier"
    greffier = "greffier"
    partie = "partie"
    admin = "admin"


class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    role = Column(SAEnum(UserRole), nullable=False, default=UserRole.partie)
    # Numéro officiel huissier / greffier
    official_number = Column(String(100), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False)
    # Clé publique RSA de l'utilisateur pour chiffrement de clés de session
    public_key_pem = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    acts_as_huissier = relationship("Act", foreign_keys="Act.huissier_id", back_populates="huissier")
    acts_as_partie = relationship("Act", foreign_keys="Act.partie_id", back_populates="partie")
    audit_logs = relationship("AuditLog", back_populates="user")
