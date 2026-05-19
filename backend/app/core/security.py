import os
import hashlib
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from jose import jwt, JWTError
from passlib.context import CryptContext
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.backends import default_backend
from ..config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def generate_rsa_keys(bits: int = 4096):
    """Génère une paire de clés RSA-4096 et les sauvegarde sur disque."""
    os.makedirs(os.path.dirname(os.path.abspath(settings.PRIVATE_KEY_PATH)), exist_ok=True)
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=bits,
        backend=default_backend(),
    )
    with open(settings.PRIVATE_KEY_PATH, "wb") as f:
        f.write(private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.TraditionalOpenSSL,
            encryption_algorithm=serialization.NoEncryption(),
        ))
    with open(settings.PUBLIC_KEY_PATH, "wb") as f:
        f.write(private_key.public_key().public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo,
        ))


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)


def create_access_token(data: Dict[str, Any], expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire, "type": "access"})
    private_key = settings.get_private_key()
    if not private_key:
        # Fallback HMAC pour dev sans clés générées
        return jwt.encode(to_encode, settings.SECRET_KEY, algorithm="HS256")
    return jwt.encode(to_encode, private_key, algorithm=settings.ALGORITHM)


def create_refresh_token(data: Dict[str, Any]) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({"exp": expire, "type": "refresh"})
    private_key = settings.get_private_key()
    if not private_key:
        return jwt.encode(to_encode, settings.SECRET_KEY, algorithm="HS256")
    return jwt.encode(to_encode, private_key, algorithm=settings.ALGORITHM)


def decode_token(token: str) -> Optional[Dict[str, Any]]:
    public_key = settings.get_public_key()
    try:
        if public_key:
            payload = jwt.decode(token, public_key, algorithms=[settings.ALGORITHM])
        else:
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
        return payload
    except JWTError:
        return None


def sha256_hash(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def compute_act_integrity_hash(act_ref: str, documents_hashes: list[str]) -> str:
    """Hash d'intégrité d'un acte = SHA-256(référence + hashes documents triés)."""
    content = act_ref + "".join(sorted(documents_hashes))
    return sha256_hash(content.encode())
