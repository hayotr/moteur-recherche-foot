import scrapy


class JoueurItem(scrapy.Item):
    page_id = scrapy.Field()
    url = scrapy.Field()
    modifie_le = scrapy.Field()
    nom = scrapy.Field()
    nom_complet = scrapy.Field()
    nationalites = scrapy.Field()
    naissance = scrapy.Field()
    lieu_naissance = scrapy.Field()
    taille = scrapy.Field()
    postes = scrapy.Field()
    pied_fort = scrapy.Field()
    equipe = scrapy.Field()
    clubs = scrapy.Field()
    biographie = scrapy.Field()
