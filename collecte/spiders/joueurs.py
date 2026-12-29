import scrapy

CLUBS = [
    "Joueur_du_Paris_Saint-Germain",
    "Joueur_du_Manchester_United_FC",
    "Joueur_du_Real_Madrid_CF",
    "Joueur_du_FC_Barcelone",
    "Joueur_du_Bayern_Munich",
]


class JoueursSpider(scrapy.Spider):
    name = "joueurs"
    allowed_domains = ["fr.wikipedia.org"]
    start_urls = [f"https://fr.wikipedia.org/wiki/Catégorie:{club}" for club in CLUBS]

    def parse(self, response):
        titre = response.css("#firstHeading ::text").getall()
        # les liens des joueurs sont rangés par lettre dans .mw-category-group
        liens = response.css("#mw-pages .mw-category-group li a")
        self.logger.info("%s : %d joueurs", "".join(titre), len(liens))

        for lien in liens:
            yield {
                "nom": lien.css("::text").get(),
                "url": response.urljoin(lien.attrib["href"]),
            }
