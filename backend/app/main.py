from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from .config import settings
from .database import Base, engine
from .routers import auth, acts, documents, users


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Création des tables au démarrage (dev / SQLite tests)
    Base.metadata.create_all(bind=engine)
    yield


limiter = Limiter(key_func=get_remote_address)

app = FastAPI(
    title="Signacte API",
    description="Plateforme de signification électronique des actes d'huissier de justice",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.get_allowed_origins(),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    return response


app.include_router(auth.router)
app.include_router(acts.router)
app.include_router(documents.router)
app.include_router(users.router)


@app.get("/health")
def health():
    from .services.blockchain import is_blockchain_available
    return {
        "status": "ok",
        "service": "Signacte API",
        "blockchain_connected": is_blockchain_available(),
    }


@app.get("/")
def root():
    return {"message": "Bienvenue sur l'API Signacte — Signification électronique sécurisée"}
