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
        exacte = {"multi_match": {"query": texte, "fields": CHAMPS, "type": "most_fields"}}
        # fautes de frappe sur le nom : 1 erreur à partir de 4 lettres, 2 à partir de 7
        approchee = {"match": {"nom": {"query": texte, "fuzziness": "AUTO:4,7"}}}
        recherche = {"bool": {"should": [exacte, approchee]}}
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
        highlight={
            "fields": {"biographie": {"fragment_size": 150, "number_of_fragments": 1}},
            "pre_tags": ["<mark>"],
            "post_tags": ["</mark>"],
            "encoder": "html",
        },
        from_=(page - 1) * taille,
        size=taille,
    )

    joueurs = []
    for hit in resultat["hits"]["hits"]:
        joueur = {"id": hit["_id"], "score": hit["_score"], **hit["_source"]}
        # le passage de la biographie qui contient les mots cherchés
        joueur["extrait"] = hit.get("highlight", {}).get("biographie", [""])[0]
        joueurs.append(joueur)

    compteurs = {}
    for nom in FILTRES:
        groupes = resultat["aggregations"][nom]["buckets"]
        compteurs[nom] = {groupe["key"]: groupe["doc_count"] for groupe in groupes}

    return {
        "total": resultat["hits"]["total"]["value"],
        "joueurs": joueurs,
        "compteurs": compteurs,
    }


def suggerer(es, debut):
    resultat = es.search(
        index=INDEX,
        query={
            "multi_match": {
                "query": debut,
                "type": "bool_prefix",
                "operator": "and",
                "fields": ["nom.suggestion", "nom.suggestion._2gram", "nom.suggestion._3gram"],
            }
        },
        source=["nom"],
        size=5,
    )
    return [hit["_source"]["nom"] for hit in resultat["hits"]["hits"]]


def afficher(titre, resultat):
    print(f"\n{titre} : {resultat['total']} résultat(s)")
    for joueur in resultat["joueurs"]:
        print(f"  {joueur['score']:.2f}  {joueur['nom']}  {joueur['postes']}")
        if joueur["extrait"]:
            print("       ", joueur["extrait"])


if __name__ == "__main__":
    es = Elasticsearch("http://localhost:9200")

    afficher("attaquant brésilien passé par Barcelone", chercher(es, "attaquant brésilien passé par Barcelone"))
    afficher("mbapé", chercher(es, "mbapé"))
    afficher("ronaldhino", chercher(es, "ronaldhino"))
    print("\nSuggestions pour « kyl » :", suggerer(es, "kyl"))
    print("Suggestions pour « kylian mb » :", suggerer(es, "kylian mb"))

    afficher("Filtre club AC Milan", chercher(es, filtres={"club": "AC Milan"}))

    tous = chercher(es)
    afficher("Tous les joueurs", tous)
    print("\nCompteurs :", tous["compteurs"]["club"])
