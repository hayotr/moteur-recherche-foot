BOT_NAME = "collecte"
SPIDER_MODULES = ["collecte.spiders"]

# Wikipédia demande aux robots de s'identifier et de donner un contact
USER_AGENT = "MoteurFootESIEE/0.1 (projet etudiant; https://github.com/hayotr)"
ROBOTSTXT_OBEY = True

# une seule page à la fois, avec 1 seconde de pause
CONCURRENT_REQUESTS_PER_DOMAIN = 1
DOWNLOAD_DELAY = 1

FEED_EXPORT_ENCODING = "utf-8"
LOG_LEVEL = "INFO"

# dans l'ordre : d'abord Mongo, ensuite Redis
ITEM_PIPELINES = {
    "collecte.pipelines.MongoPipeline": 300,
    "collecte.pipelines.RedisPipeline": 400,
}
