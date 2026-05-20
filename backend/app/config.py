from pydantic_settings import BaseSettings
from typing import List
import os


class Settings(BaseSettings):
    # Base
    ENVIRONMENT: str = "development"
    SECRET_KEY: str = "changeme"

    # JWT RS256
    PRIVATE_KEY_PATH: str = "./keys/private.pem"
    PUBLIC_KEY_PATH: str = "./keys/public.pem"
    ALGORITHM: str = "RS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # Base de données
    DATABASE_URL: str = "postgresql://signacte:signacte_secret@localhost/signacte"

    # Redis
    REDIS_URL: str = "redis://localhost:6379"

    # Blockchain Ethereum
    ETHEREUM_RPC_URL: str = "http://localhost:8545"
    CONTRACT_ADDRESS: str = ""

    # Chiffrement AES-256-GCM (32 bytes hex)
    ENCRYPTION_KEY: str = ""

    # Stockage documents
    STORAGE_PATH: str = "./storage"
    MAX_FILE_SIZE_MB: int = 50

    # Email SMTP (optionnel — logs console si non configuré)
    SMTP_HOST: str = ""
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    EMAIL_FROM: str = "noreply@signacte.fr"

    # CORS
    ALLOWED_ORIGINS: str = "http://localhost:5173"

    def get_allowed_origins(self) -> List[str]:
        return [o.strip() for o in self.ALLOWED_ORIGINS.split(",")]

    def get_private_key(self) -> str:
        path = os.path.abspath(self.PRIVATE_KEY_PATH)
        if os.path.exists(path):
            with open(path, "r") as f:
                return f.read()
        return ""

    def get_public_key(self) -> str:
        path = os.path.abspath(self.PUBLIC_KEY_PATH)
        if os.path.exists(path):
            with open(path, "r") as f:
                return f.read()
        return ""

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
