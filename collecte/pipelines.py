import os
from datetime import datetime, timezone

import redis
from pymongo import MongoClient

from collecte.spiders.joueurs import URLS_VUES


class MongoPipeline:
    def open_spider(self):
        self.client = MongoClient(os.getenv("MONGO_URL", "mongodb://localhost:27017"))
        self.bruts = self.client["foot"]["joueurs_bruts"]
        # pour retrouver rapidement les dernières fiches collectées
        self.bruts.create_index("collecte_le")

    def close_spider(self):
        self.client.close()

    def process_item(self, item):
        joueur = dict(item)
        joueur["collecte_le"] = datetime.now(timezone.utc)

        # même joueur = même identifiant : la fiche est remplacée, pas ajoutée
        identifiant = joueur.pop("page_id")
        self.bruts.update_one({"_id": identifiant}, {"$set": joueur}, upsert=True)
        return item


class RedisPipeline:
    """Passe après Mongo : une page est marquée comme vue seulement si elle est enregistrée."""

    def open_spider(self):
        self.redis = redis.Redis.from_url(os.getenv("REDIS_URL", "redis://localhost:6379"))

    def process_item(self, item):
        self.redis.sadd(URLS_VUES, item["url"])
        return item
