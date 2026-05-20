import os
import uuid
from datetime import datetime
from sqlalchemy.orm import Session
from ..models.act import Act, ActStatus
from ..models.blockchain_anchor import BlockchainAnchor
from ..models.audit import AuditLog
from ..core.security import compute_act_integrity_hash, sha256_hash
from .blockchain import anchor_act_on_blockchain, is_blockchain_available
import json


def _compute_audit_chain_hash(entry_data: dict, previous_hash: str | None) -> str:
    content = json.dumps(entry_data, sort_keys=True, default=str)
    payload = (previous_hash or "") + content
    return sha256_hash(payload.encode())


def add_audit_entry(
    db: Session,
    action: str,
    act_id=None,
    user_id=None,
    ip_address: str = None,
    user_agent: str = None,
    metadata: dict = None,
) -> AuditLog:
    """Crée une entrée d'audit chaînée."""
    last = (
        db.query(AuditLog)
        .filter(AuditLog.act_id == act_id)
        .order_by(AuditLog.created_at.desc())
        .first()
    )
    previous_hash = last.entry_hash if last else None

    entry_data = {
        "action": action,
        "act_id": str(act_id) if act_id else None,
        "user_id": str(user_id) if user_id else None,
        "metadata": metadata,
        "timestamp": datetime.utcnow().isoformat(),
    }
    entry_hash = _compute_audit_chain_hash(entry_data, previous_hash)

    log = AuditLog(
        act_id=act_id,
        user_id=user_id,
        action=action,
        ip_address=ip_address,
        user_agent=user_agent,
        event_data=metadata,
        previous_hash=previous_hash,
        entry_hash=entry_hash,
    )
    db.add(log)
    db.commit()
    db.refresh(log)
    return log


def signify_act(db: Session, act: Act, huissier_user, request_meta: dict = None) -> Act:
    """
    Déclenche la signification d'un acte :
    1. Calcule le hash d'intégrité final
    2. Ancre sur la blockchain
    3. Met à jour le statut
    4. Crée l'entrée d'audit
    """
    doc_hashes = [d.sha256_hash for d in act.documents]
    integrity_hash = compute_act_integrity_hash(act.reference, doc_hashes)
    act.integrity_hash = integrity_hash
    act.status = ActStatus.signifie
    act.signified_at = datetime.utcnow()
    db.add(act)
    db.flush()

    # Ancrage blockchain
    blockchain_result = None
    if is_blockchain_available():
        blockchain_result = anchor_act_on_blockchain(
            act_reference=act.reference,
            act_hash=integrity_hash,
            huissier_address="",
            partie_address="",
        )

    if blockchain_result:
        anchor = BlockchainAnchor(
            act_id=act.id,
            tx_hash=blockchain_result["tx_hash"],
            block_number=blockchain_result.get("block_number"),
            block_hash=blockchain_result.get("block_hash"),
            gas_used=blockchain_result.get("gas_used"),
            act_hash=integrity_hash,
            confirmed=blockchain_result.get("status", "pending"),
            confirmed_at=datetime.utcnow() if blockchain_result.get("status") == "confirmed" else None,
        )
    else:
        # Blockchain indisponible : ancrage simulé (dev)
        anchor = BlockchainAnchor(
            act_id=act.id,
            tx_hash="0x" + sha256_hash(integrity_hash.encode())[:64],
            act_hash=integrity_hash,
            confirmed="simulated",
        )
    db.add(anchor)

    add_audit_entry(
        db=db,
        action="ACT_SIGNIFIED",
        act_id=act.id,
        user_id=huissier_user.id,
        ip_address=(request_meta or {}).get("ip"),
        user_agent=(request_meta or {}).get("user_agent"),
        metadata={
            "integrity_hash": integrity_hash,
            "blockchain_tx": anchor.tx_hash,
            "documents_count": len(doc_hashes),
        },
    )

    db.commit()
    db.refresh(act)
    return act
