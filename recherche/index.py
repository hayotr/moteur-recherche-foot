from elasticsearch import Elasticsearch

INDEX = "joueurs"

SETTINGS = {
    "number_of_replicas": 0,  # un seul serveur, donc pas de copie
    "analysis": {
        "filter": {
            "elision_fr": {
                "type": "elision",
                "articles_case": True,
                "articles": ["l", "d", "j", "m", "n", "s", "c", "t", "qu"],
            },
            "stop_fr": {"type": "stop", "stopwords": "_french_"},
            "racine_fr": {"type": "stemmer", "language": "light_french"},
        },
        "analyzer": {
            # pour les phrases : enlève les mots vides et garde la racine des mots
            "francais": {
                "tokenizer": "standard",
                "filter": ["elision_fr", "lowercase", "stop_fr", "racine_fr", "asciifolding"],
            },
            # pour les noms propres : on enlève seulement les majuscules et les accents
            "noms": {
                "tokenizer": "standard",
                "filter": ["lowercase", "asciifolding"],
            },
        },
    },
}


def texte_et_filtre(analyzer):
    # text pour la recherche, keyword pour les filtres et les compteurs
    return {
        "type": "text",
        "analyzer": analyzer,
        "fields": {"keyword": {"type": "keyword"}},
    }


MAPPINGS = {
    "dynamic": "strict",  # un champ inconnu provoque une erreur
    "properties": {
        "nom": {
            "type": "text",
            "analyzer": "noms",
            "fields": {
                "keyword": {"type": "keyword"},
                # prépare les débuts de mots pour l'autocomplétion
                "suggestion": {"type": "search_as_you_type", "analyzer": "noms"},
            },
        },
        "nom_complet": {"type": "text", "analyzer": "noms"},
        "nationalites": texte_et_filtre("francais"),
        "date_naissance": {"type": "date"},
        "lieu_naissance": texte_et_filtre("noms"),
        "taille_cm": {"type": "short"},
        "postes": texte_et_filtre("francais"),
        "pied_fort": {"type": "keyword"},
        "club_actuel": texte_et_filtre("noms"),
        "clubs": texte_et_filtre("noms"),
        "biographie": {"type": "text", "analyzer": "francais"},
        "url": {"type": "keyword", "index": False},  # affiché, jamais cherché
        "modifie_le": {"type": "date"},
    },
}


def creer_index(es):
    if es.indices.exists(index=INDEX):
        es.indices.delete(index=INDEX)
    es.indices.create(index=INDEX, settings=SETTINGS, mappings=MAPPINGS)


def analyser(es, analyzer, texte):
    resultat = es.indices.analyze(index=INDEX, analyzer=analyzer, text=texte)
    return [token["token"] for token in resultat["tokens"]]


if __name__ == "__main__":
    es = Elasticsearch("http://localhost:9200")
    creer_index(es)
    print("Index créé")

    print(analyser(es, "francais", "Les attaquants brésiliens passés par l'Espagne"))
    print(analyser(es, "francais", "attaquant brésilienne"))
    print(analyser(es, "noms", "Kylian Mbappé"))
