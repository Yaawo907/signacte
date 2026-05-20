from pydantic import BaseModel, Field
from uuid import UUID
from datetime import datetime
from typing import Optional, List
from ..models.act import ActStatus, ActType
from .user import UserOut


class ActCreate(BaseModel):
    type: ActType
    subject: str = Field(min_length=5, max_length=500)
    description: Optional[str] = None
    partie_id: UUID


class ActOut(BaseModel):
    id: UUID
    reference: str
    type: ActType
    status: ActStatus
    subject: str
    description: Optional[str]
    huissier_id: UUID
    partie_id: UUID
    integrity_hash: Optional[str]
    signified_at: Optional[datetime]
    expires_at: Optional[datetime]
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True


class ActDetail(ActOut):
    huissier: UserOut
    partie: UserOut
    documents: List["DocumentOut"] = []
    blockchain_anchor: Optional["BlockchainAnchorOut"] = None
    audit_logs: List["AuditLogOut"] = []


class BlockchainAnchorOut(BaseModel):
    tx_hash: str
    block_number: Optional[int]
    block_hash: Optional[str]
    gas_used: Optional[int]
    act_hash: str
    confirmed: str
    network_id: Optional[int]
    created_at: datetime
    confirmed_at: Optional[datetime]

    class Config:
        from_attributes = True


class DocumentOut(BaseModel):
    id: UUID
    filename_original: str
    content_type: str
    size_bytes: int
    sha256_hash: str
    is_main: bool
    created_at: datetime

    class Config:
        from_attributes = True


class AuditLogOut(BaseModel):
    id: UUID
    action: str
    ip_address: Optional[str]
    entry_hash: str
    previous_hash: Optional[str]
    event_data: Optional[dict]
    created_at: datetime

    class Config:
        from_attributes = True
