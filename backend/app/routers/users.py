from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import List
from ..database import get_db
from ..models.user import User, UserRole
from ..schemas.user import UserOut
from ..core.dependencies import get_current_user, require_role

router = APIRouter(prefix="/users", tags=["Utilisateurs"])


@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user


@router.get("/search", response_model=List[UserOut])
def search_users(
    q: str = Query(default="", min_length=0, description="Nom ou email"),
    role: UserRole | None = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Recherche d'utilisateurs pour sélectionner une partie lors de la création d'acte."""
    query = db.query(User).filter(User.is_active == True)  # noqa: E712
    if q:
        like = f"%{q}%"
        query = query.filter(
            User.full_name.ilike(like) | User.email.ilike(like)
        )
    if role:
        query = query.filter(User.role == role)
    # On n'expose jamais les admins dans la recherche
    query = query.filter(User.role != UserRole.admin)
    return query.order_by(User.full_name).limit(20).all()


@router.get("/", response_model=List[UserOut])
def list_users(
    db: Session = Depends(get_db),
    _: User = Depends(require_role(UserRole.admin, UserRole.greffier)),
):
    """Liste complète des utilisateurs (admin/greffier uniquement)."""
    return db.query(User).order_by(User.created_at.desc()).all()


@router.patch("/{user_id}/deactivate", response_model=UserOut)
def deactivate_user(
    user_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.admin)),
):
    from uuid import UUID
    user = db.query(User).filter(User.id == UUID(user_id)).first()
    if not user:
        from fastapi import HTTPException
        raise HTTPException(status_code=404, detail="Utilisateur introuvable")
    user.is_active = False
    db.commit()
    db.refresh(user)
    return user
