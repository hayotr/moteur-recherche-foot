"""Met quelques joueurs dans Mongo, pour travailler sans attendre la collecte."""
import json

from pymongo import MongoClient

with open("recherche/exemples.json", encoding="utf-8") as fichier:
    joueurs = json.load(fichier)

collection = MongoClient("mongodb://localhost:27017")["foot"]["joueurs"]
for joueur in joueurs:
    collection.replace_one({"_id": joueur["_id"]}, joueur, upsert=True)

print(collection.count_documents({}), "joueurs dans Mongo")
