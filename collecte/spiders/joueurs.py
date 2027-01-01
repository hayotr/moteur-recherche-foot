import os

import redis
import scrapy

from collecte.items import JoueurItem

URLS_VUES = "urls_vues"

CLUBS = [
    "Joueur_du_Paris_Saint-Germain",
    "Joueur_du_Manchester_United_FC",
    "Joueur_du_Real_Madrid_CF",
    "Joueur_du_FC_Barcelone",
    "Joueur_du_Bayern_Munich",
]


def texte(selecteur):
    """Tout le texte d'une balise, sans les numéros de référence comme [1]."""
    morceaux = selecteur.xpath(
        './/text()[not(ancestor::sup[contains(@class, "reference")]) and not(ancestor::style)]'
    ).getall()
    return " ".join("".join(morceaux).split())


class JoueursSpider(scrapy.Spider):
    name = "joueurs"
    allowed_domains = ["fr.wikipedia.org"]
    start_urls = [f"https://fr.wikipedia.org/wiki/Catégorie:{club}" for club in CLUBS]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.redis = redis.Redis.from_url(os.getenv("REDIS_URL", "redis://localhost:6379"))

    def parse(self, response):
        titre = response.css("#firstHeading ::text").getall()
        # les liens des joueurs sont rangés par lettre dans .mw-category-group
        liens = response.css("#mw-pages .mw-category-group li a")
        deja_vus = 0

        for lien in liens:
            requete = response.follow(lien, callback=self.parse_joueur)
            if self.redis.sismember(URLS_VUES, requete.url):
                deja_vus += 1
            else:
                yield requete

        self.logger.info("%s : %d joueurs, %d déjà vus", "".join(titre), len(liens), deja_vus)

    def parse_joueur(self, response):
        infobox = response.css("table.infobox")
        if not infobox:
            self.logger.warning("Pas d'infobox : %s", response.url)
            self.redis.sadd(URLS_VUES, response.url)
            return

        def ligne(titre):
            # la case de droite de l'infobox, par exemple ligne("Poste")
            return infobox.xpath(".//tr[normalize-space(th)=$titre]/td", titre=titre)[:1]

        def texte_ligne(titre):
            return texte(ligne(titre)) if ligne(titre) else None

        naissance = ligne("Naissance")
        categories = response.css("#mw-normal-catlinks li a::text").getall()
        paragraphes = [texte(p) for p in response.css(".mw-parser-output section > p")]

        yield JoueurItem(
            page_id=response.css("script").re_first(r'"wgArticleId":(\d+)'),
            url=response.url,
            modifie_le=response.css("script").re_first(r'"dateModified":"([^"]+)"'),
            nom=texte(response.css("#firstHeading")),
            nom_complet=texte_ligne("Nom"),
            nationalites=ligne("Nationalité").css("a:not([href^='#'])::text").getall(),
            naissance=texte(naissance.css("time")) if naissance.css("time") else None,
            lieu_naissance=texte(naissance.xpath("./a[1]")) if naissance.xpath("./a[1]") else None,
            taille=texte_ligne("Taille"),
            postes=ligne("Poste").css("a:not([href^='#'])::text").getall(),
            pied_fort=texte_ligne("Pied fort"),
            equipe=texte_ligne("Équipe"),
            clubs=[c for c in categories if c.startswith("Joueur d")],
            # le début de l'article suffit pour la recherche
            biographie=[p for p in paragraphes if p][:10],
        )
