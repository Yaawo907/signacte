import os
import uuid
import aiofiles
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from ..database import get_db
from ..models.act import Act
from ..models.document import Document
from ..models.user import User, UserRole
from ..core.dependencies import get_current_user, get_current_huissier
from ..services.crypto import encrypt_document, decrypt_document, sha256_file
from ..config import settings
import io

router = APIRouter(prefix="/documents", tags=["Documents"])

MAX_BYTES = settings.MAX_FILE_SIZE_MB * 1024 * 1024
ALLOWED_TYPES = {"application/pdf", "image/jpeg", "image/png", "application/msword",
                 "application/vnd.openxmlformats-officedocument.wordprocessingml.document"}


@router.post("/upload")
async def upload_document(
    act_id: uuid.UUID = Form(...),
    is_main: bool = Form(False),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_huissier),
):
    act = db.query(Act).filter(Act.id == act_id, Act.huissier_id == current_user.id).first()
    if not act:
        raise HTTPException(status_code=404, detail="Acte introuvable")
    if act.status.value == "signifie":
        raise HTTPException(status_code=409, detail="Impossible d'ajouter des documents à un acte signifié")
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(status_code=415, detail=f"Type de fichier non autorisé : {file.content_type}")

    content = await file.read()
    if len(content) > MAX_BYTES:
        raise HTTPException(status_code=413, detail=f"Fichier trop volumineux (max {settings.MAX_FILE_SIZE_MB} Mo)")

    file_hash = sha256_file(content)
    ciphertext, iv_hex, tag_hex = encrypt_document(content)

    stored_name = f"{uuid.uuid4().hex}.enc"
    storage_dir = os.path.abspath(settings.STORAGE_PATH)
    os.makedirs(storage_dir, exist_ok=True)
    stored_path = os.path.join(storage_dir, stored_name)

    async with aiofiles.open(stored_path, "wb") as f:
        await f.write(ciphertext)

    doc = Document(
        act_id=act_id,
        filename_original=file.filename,
        filename_stored=stored_name,
        content_type=file.content_type,
        size_bytes=len(content),
        sha256_hash=file_hash,
        encryption_iv=iv_hex,
        encryption_tag=tag_hex,
        is_main=is_main,
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)
    return {
        "id": str(doc.id),
        "filename": doc.filename_original,
        "sha256_hash": doc.sha256_hash,
        "size_bytes": doc.size_bytes,
    }


@router.get("/{document_id}/download")
async def download_document(
    document_id: uuid.UUID,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    doc = db.query(Document).filter(Document.id == document_id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document introuvable")
    act = db.query(Act).filter(Act.id == doc.act_id).first()
    if current_user.role not in (UserRole.admin, UserRole.greffier):
        if act.huissier_id != current_user.id and act.partie_id != current_user.id:
            raise HTTPException(status_code=403, detail="Accès non autorisé")

    stored_path = os.path.join(os.path.abspath(settings.STORAGE_PATH), doc.filename_stored)
    if not os.path.exists(stored_path):
        raise HTTPException(status_code=404, detail="Fichier introuvable sur le serveur")

    async with aiofiles.open(stored_path, "rb") as f:
        ciphertext = await f.read()

    plaintext = decrypt_document(ciphertext, doc.encryption_iv, doc.encryption_tag)

    return StreamingResponse(
        io.BytesIO(plaintext),
        media_type=doc.content_type,
        headers={"Content-Disposition": f'attachment; filename="{doc.filename_original}"'},
    )
