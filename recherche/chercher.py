from elasticsearch import Elasticsearch

from recherche.index import INDEX

# le chiffre après ^ donne plus de poids à un champ
CHAMPS = ["nom^4", "postes^2", "nationalites^2", "clubs^2", "nom_complet", "biographie"]

FILTRES = {
    "poste": "postes.keyword",
    "nationalite": "nationalites.keyword",
    "club": "clubs.keyword",
}


def construire_requete(texte, filtres):
    if texte:
        recherche = {"multi_match": {"query": texte, "fields": CHAMPS, "type": "most_fields"}}
    else:
        recherche = {"match_all": {}}

    # un filtre garde ou enlève un joueur, sans changer son score
    conditions = [
        {"term": {FILTRES[nom]: valeur}} for nom, valeur in filtres.items() if valeur
    ]
    return {"bool": {"must": recherche, "filter": conditions}}


def chercher(es, texte="", filtres=None, page=1, taille=10):
    resultat = es.search(
        index=INDEX,
        query=construire_requete(texte, filtres or {}),
        # un compteur par filtre, par exemple 12 attaquants et 5 gardiens
        aggs={nom: {"terms": {"field": champ, "size": 15}} for nom, champ in FILTRES.items()},
        from_=(page - 1) * taille,
        size=taille,
    )

    joueurs = []
    for hit in resultat["hits"]["hits"]:
        joueurs.append({"id": hit["_id"], "score": hit["_score"], **hit["_source"]})

    compteurs = {}
    for nom in FILTRES:
        groupes = resultat["aggregations"][nom]["buckets"]
        compteurs[nom] = {groupe["key"]: groupe["doc_count"] for groupe in groupes}

    return {
        "total": resultat["hits"]["total"]["value"],
        "joueurs": joueurs,
        "compteurs": compteurs,
    }


def afficher(titre, resultat):
    print(f"\n{titre} : {resultat['total']} résultat(s)")
    for joueur in resultat["joueurs"]:
        print(f"  {joueur['score']:.2f}  {joueur['nom']}  {joueur['postes']}")


if __name__ == "__main__":
    es = Elasticsearch("http://localhost:9200")

    afficher("attaquant brésilien passé par Barcelone", chercher(es, "attaquant brésilien passé par Barcelone"))
    afficher("Filtre club AC Milan", chercher(es, filtres={"club": "AC Milan"}))

    tous = chercher(es)
    afficher("Tous les joueurs", tous)
    print("\nCompteurs :", tous["compteurs"]["club"])
