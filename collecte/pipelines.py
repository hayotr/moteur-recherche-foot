import os
from datetime import datetime, timezone

from pymongo import MongoClient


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
