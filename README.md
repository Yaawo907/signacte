# Signacte — Plateforme de Signification Électronique

Plateforme sécurisée de signification électronique des actes d'huissier de justice, ancrée sur la blockchain Ethereum pour une traçabilité irréfutable.

## Architecture

```
signacte/
├── backend/        FastAPI · Python · PostgreSQL · Redis
├── frontend/       React · TypeScript · TailwindCSS · Vite
├── blockchain/     Solidity 0.8.x · Web3.py · Ganache (dev)
└── docker-compose.yml
```

## Sécurité

| Couche | Technologie |
|--------|-------------|
| Authentification | JWT RS256 (clés asymétriques 4096 bits) |
| Chiffrement documents | AES-256-GCM |
| Échange de clés | RSA-4096 + OAEP |
| Traçabilité | Smart contract Ethereum immuable |
| Transport | TLS 1.3 (prod) |
| Accès | RBAC : huissier · greffier · partie · admin |

## Démarrage rapide

```bash
# Copier et configurer les variables d'environnement
cp backend/.env.example backend/.env

# Générer les clés RSA pour les JWT
cd backend && python -c "from app.core.security import generate_rsa_keys; generate_rsa_keys()"

# Lancer la stack complète
docker-compose up -d

# Migrations base de données
docker-compose exec backend alembic upgrade head

# Déployer le smart contract (réseau local Ganache)
docker-compose exec backend python /blockchain/deploy.py
```

## URLs

| Service | URL |
|---------|-----|
| Frontend | http://localhost:5173 |
| API | http://localhost:8000 |
| Docs API | http://localhost:8000/docs |
| Ganache | http://localhost:8545 |

## Rôles

- **huissier** : crée et envoie les actes
- **greffier** : valide et archive
- **partie** : consulte les actes la concernant
- **admin** : gestion de la plateforme

## Flux de signification

1. L'huissier crée un acte et téléverse les documents (chiffrés AES-256-GCM)
2. Le système génère un hash SHA-256 de l'ensemble
3. Le hash + métadonnées sont ancrés sur la blockchain Ethereum
4. La partie est notifiée et peut consulter l'acte via son espace sécurisé
5. Chaque action génère une entrée d'audit horodatée et signée

## Conformité

Conçu pour respecter :
- Règlement (UE) 910/2014 (eIDAS) sur les signatures électroniques
- Décret n°2005-972 sur la signification par voie électronique
- RGPD pour la protection des données personnelles
