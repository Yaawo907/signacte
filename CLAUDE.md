# Signacte — Guide développeur

## Commandes essentielles

### Backend (FastAPI)
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
pytest tests/
```

### Frontend (React + Vite)
```bash
cd frontend
npm install
npm run dev        # dev server port 5173
npm run build      # build prod
npm run typecheck  # vérification TypeScript
```

### Blockchain
```bash
cd blockchain
python deploy.py   # déploie Signacte.sol sur Ganache local
```

### Docker (stack complète)
```bash
docker-compose up -d
docker-compose logs -f backend
docker-compose exec backend alembic upgrade head
```

## Structure critique

- `backend/app/services/crypto.py` — tout le chiffrement AES-256-GCM + RSA
- `backend/app/services/blockchain.py` — ancrage Ethereum via Web3.py
- `backend/app/core/security.py` — JWT RS256, hachage, vérification
- `blockchain/contracts/Signacte.sol` — smart contract d'audit immuable
- `frontend/src/store/authStore.ts` — état global auth (Zustand)

## Variables d'environnement requises (backend/.env)

```
DATABASE_URL=postgresql://signacte:password@localhost/signacte
REDIS_URL=redis://localhost:6379
SECRET_KEY=<généré automatiquement>
PRIVATE_KEY_PATH=./keys/private.pem
PUBLIC_KEY_PATH=./keys/public.pem
ETHEREUM_RPC_URL=http://localhost:8545
CONTRACT_ADDRESS=<après déploiement>
ENCRYPTION_KEY=<32 bytes hex>
```

## Conventions

- Tous les endpoints API retournent `{"data": ..., "message": "..."}` en succès
- Les erreurs suivent `{"detail": "...", "code": "ERROR_CODE"}`
- Les dates sont en ISO 8601 UTC
- Les documents sont stockés chiffrés dans `backend/storage/`
- Les logs d'audit sont immuables (pas de UPDATE/DELETE sur audit_logs)
