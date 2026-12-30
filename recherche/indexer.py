"""Reconstruit tout l'index Elasticsearch à partir de Mongo."""
from elasticsearch import Elasticsearch
from elasticsearch.helpers import bulk
from pymongo import MongoClient

from recherche.index import INDEX, creer_index


def preparer(joueurs):
    for joueur in joueurs:
        # l'identifiant Mongo devient l'identifiant Elasticsearch
        identifiant = joueur.pop("_id")
        yield {"_index": INDEX, "_id": identifiant, "_source": joueur}


def reconstruire(es, collection):
    creer_index(es)
    bulk(es, preparer(collection.find()))
    es.indices.refresh(index=INDEX)
    return es.count(index=INDEX)["count"]


if __name__ == "__main__":
    es = Elasticsearch("http://localhost:9200")
    collection = MongoClient("mongodb://localhost:27017")["foot"]["joueurs"]

    total = reconstruire(es, collection)
    print(collection.count_documents({}), "joueurs dans Mongo,", total, "dans Elasticsearch")
