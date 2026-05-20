import uuid
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, Request, BackgroundTasks
from sqlalchemy.orm import Session, joinedload
from ..database import get_db
from ..models.act import Act, ActStatus
from ..models.user import User, UserRole
from ..schemas.act import ActCreate, ActOut, ActDetail
from ..core.dependencies import get_current_user, get_current_huissier
from ..services.signification import signify_act, add_audit_entry
from ..services.email import notify_signification
from typing import List

router = APIRouter(prefix="/acts", tags=["Actes"])


def _generate_reference() -> str:
    now = datetime.utcnow()
    return f"SIG-{now.year}{now.month:02d}{now.day:02d}-{uuid.uuid4().hex[:8].upper()}"


@router.post("/", response_model=ActOut, status_code=201)
def create_act(
    payload: ActCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_huissier),
):
    partie = db.query(User).filter(User.id == payload.partie_id).first()
    if not partie:
        raise HTTPException(status_code=404, detail="Partie introuvable")
    act = Act(
        reference=_generate_reference(),
        type=payload.type,
        subject=payload.subject,
        description=payload.description,
        huissier_id=current_user.id,
        partie_id=payload.partie_id,
    )
    db.add(act)
    db.flush()
    add_audit_entry(db, "ACT_CREATED", act_id=act.id, user_id=current_user.id)
    db.commit()
    db.refresh(act)
    return act


@router.get("/", response_model=List[ActOut])
def list_acts(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    q = db.query(Act)
    if current_user.role == UserRole.huissier:
        q = q.filter(Act.huissier_id == current_user.id)
    elif current_user.role == UserRole.partie:
        q = q.filter(Act.partie_id == current_user.id)
    return q.order_by(Act.created_at.desc()).all()


@router.get("/{act_id}", response_model=ActDetail)
def get_act(
    act_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    act = (
        db.query(Act)
        .options(
            joinedload(Act.huissier),
            joinedload(Act.partie),
            joinedload(Act.documents),
            joinedload(Act.blockchain_anchor),
            joinedload(Act.audit_logs),
        )
        .filter(Act.id == act_id)
        .first()
    )
    if not act:
        raise HTTPException(status_code=404, detail="Acte introuvable")
    # Contrôle d'accès : huissier responsable, partie concernée, ou admin
    if current_user.role not in (UserRole.admin, UserRole.greffier):
        if act.huissier_id != current_user.id and act.partie_id != current_user.id:
            raise HTTPException(status_code=403, detail="Accès non autorisé à cet acte")
    return act


@router.post("/{act_id}/signify", response_model=ActDetail)
def signify(
    act_id: uuid.UUID,
    request: Request,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_huissier),
):
    act = db.query(Act).filter(Act.id == act_id, Act.huissier_id == current_user.id).first()
    if not act:
        raise HTTPException(status_code=404, detail="Acte introuvable")
    if act.status == ActStatus.signifie:
        raise HTTPException(status_code=409, detail="Acte déjà signifié")
    if not act.documents:
        raise HTTPException(status_code=422, detail="Impossible de signifier un acte sans document")
    request_meta = {
        "ip": request.client.host if request.client else None,
        "user_agent": request.headers.get("user-agent"),
    }
    act = signify_act(db, act, current_user, request_meta)
    db.refresh(act)
    partie = db.query(User).filter(User.id == act.partie_id).first()
    if partie:
        tx = act.blockchain_anchor.tx_hash if act.blockchain_anchor else None
        background_tasks.add_task(
            notify_signification,
            partie.email, partie.full_name,
            act.reference, act.subject,
            current_user.full_name, tx,
        )
    return db.query(Act).options(
        joinedload(Act.huissier),
        joinedload(Act.partie),
        joinedload(Act.documents),
        joinedload(Act.blockchain_anchor),
        joinedload(Act.audit_logs),
    ).filter(Act.id == act_id).first()


@router.get("/{act_id}/audit", response_model=List[dict])
def get_audit(
    act_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    act = db.query(Act).filter(Act.id == act_id).first()
    if not act:
        raise HTTPException(status_code=404, detail="Acte introuvable")
    if current_user.role not in (UserRole.admin, UserRole.greffier):
        if act.huissier_id != current_user.id and act.partie_id != current_user.id:
            raise HTTPException(status_code=403, detail="Accès interdit")
    from ..models.audit import AuditLog
    logs = (
        db.query(AuditLog)
        .filter(AuditLog.act_id == act_id)
        .order_by(AuditLog.created_at.asc())
        .all()
    )
    return [
        {
            "id": str(log.id),
            "action": log.action,
            "entry_hash": log.entry_hash,
            "previous_hash": log.previous_hash,
            "ip_address": log.ip_address,
            "event_data": log.event_data,
            "created_at": log.created_at.isoformat(),
        }
        for log in logs
    ]
