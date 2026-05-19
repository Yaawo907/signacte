import uuid
from datetime import datetime
from sqlalchemy import Column, String, DateTime, ForeignKey, Integer, BigInteger
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from ..database import Base


class BlockchainAnchor(Base):
    __tablename__ = "blockchain_anchors"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    act_id = Column(UUID(as_uuid=True), ForeignKey("acts.id"), nullable=False, unique=True)
    # Hash de transaction Ethereum
    tx_hash = Column(String(66), nullable=False, unique=True)
    block_number = Column(BigInteger, nullable=True)
    block_hash = Column(String(66), nullable=True)
    # Gas consommé
    gas_used = Column(Integer, nullable=True)
    # Hash de l'acte ancré (SHA-256)
    act_hash = Column(String(64), nullable=False)
    # Statut de confirmation blockchain
    confirmed = Column(String(20), default="pending", nullable=False)
    network_id = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    confirmed_at = Column(DateTime, nullable=True)

    act = relationship("Act", back_populates="blockchain_anchor")
