# Moteur de recherche de joueurs de football

Projet Data Engineering E4 DSIA 2026-2027, par Rani Hayot et Alexis.

Le but est de chercher des joueurs en texte libre, par exemple « attaquant brésilien passé par Barcelone », à partir de pages collectées sur Wikipédia.

## Architecture prévue

```mermaid
flowchart LR
    wiki["Wikipédia"] --> scrapy["Scrapy"]
    scrapy <--> redis[("Redis")]
    scrapy --> mongo[("MongoDB")]
    mongo --> es[("Elasticsearch")]
    es <--> api["API FastAPI"]
    api <--> redis
    api <--> front["Page web"]
```

## Organisation

- `collecte/` : Scrapy, MongoDB et URLs déjà vues dans Redis
- `recherche/` : Elasticsearch, API, cache Redis et page web
- `scripts/` : scripts utilitaires

## Installation

```bash
uv sync
docker compose up -d
```
