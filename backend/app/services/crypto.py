import os
import hashlib
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.asymmetric import padding as asym_padding, rsa
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.backends import default_backend
from ..config import settings


def _get_aes_key() -> bytes:
    """Récupère ou génère la clé AES-256 (32 bytes)."""
    hex_key = settings.ENCRYPTION_KEY
    if hex_key and len(hex_key) == 64:
        return bytes.fromhex(hex_key)
    # Dérive depuis SECRET_KEY si pas configuré (dev uniquement)
    return hashlib.sha256(settings.SECRET_KEY.encode()).digest()


def encrypt_document(plaintext: bytes) -> tuple[bytes, str, str]:
    """
    Chiffre un document avec AES-256-GCM.
    Retourne (ciphertext_avec_tag, iv_hex, tag_hex).
    Le tag GCM est les 16 derniers bytes du ciphertext retourné par AESGCM.
    """
    key = _get_aes_key()
    iv = os.urandom(12)  # 96 bits recommandé pour GCM
    aesgcm = AESGCM(key)
    ciphertext_with_tag = aesgcm.encrypt(iv, plaintext, None)
    # AESGCM ajoute le tag (16 bytes) à la fin du ciphertext
    tag = ciphertext_with_tag[-16:]
    ciphertext = ciphertext_with_tag[:-16]
    return ciphertext_with_tag, iv.hex(), tag.hex()


def decrypt_document(ciphertext_with_tag: bytes, iv_hex: str, tag_hex: str) -> bytes:
    """Déchiffre un document AES-256-GCM et vérifie l'authenticité."""
    key = _get_aes_key()
    iv = bytes.fromhex(iv_hex)
    aesgcm = AESGCM(key)
    return aesgcm.decrypt(iv, ciphertext_with_tag, None)


def sha256_file(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def generate_user_rsa_keypair() -> tuple[str, str]:
    """Génère une paire RSA-4096 pour un utilisateur. Retourne (private_pem, public_pem)."""
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=4096,
        backend=default_backend(),
    )
    private_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    ).decode()
    public_pem = private_key.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    ).decode()
    return private_pem, public_pem


def encrypt_with_public_key(public_pem: str, data: bytes) -> bytes:
    """Chiffre des données (ex: clé de session) avec la clé publique RSA d'un utilisateur."""
    pub_key = serialization.load_pem_public_key(public_pem.encode(), backend=default_backend())
    return pub_key.encrypt(
        data,
        asym_padding.OAEP(
            mgf=asym_padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None,
        ),
    )


def decrypt_with_private_key(private_pem: str, ciphertext: bytes) -> bytes:
    """Déchiffre des données avec la clé privée RSA."""
    priv_key = serialization.load_pem_private_key(private_pem.encode(), password=None, backend=default_backend())
    return priv_key.decrypt(
        ciphertext,
        asym_padding.OAEP(
            mgf=asym_padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None,
        ),
    )
