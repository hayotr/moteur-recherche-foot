"""Teste si Wikipédia peut servir de source, et garde quelques pages pour préparer les spiders."""
import os
import time
import zipfile
from pathlib import Path
from urllib.parse import quote, urljoin
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup

BASE = os.environ.get("BASE", "https://fr.wikipedia.org")
# Wikimedia demande un user agent qui identifie le projet et donne un contact
USER_AGENT = "MoteurFootESIEE/0.1 (projet etudiant; https://github.com/hayotr)"
PAGES = {
    "categorie": "/wiki/Catégorie:Joueur_du_Paris_Saint-Germain",
    "mbappe": "/wiki/Kylian_Mbappé",
    "ronaldinho": "/wiki/Ronaldinho",
    "pauleta": "/wiki/Pauleta",
}

out = Path.home() / "Downloads" / "test_wikipedia.zip"
session = requests.Session()
session.headers["User-Agent"] = USER_AGENT


def get(url):
    time.sleep(1)
    response = session.get(url, timeout=20)
    print(response.status_code, url)
    return response


with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as archive:
    robots = get(BASE + "/robots.txt")
    archive.writestr("robots.txt", robots.content)
    rules = RobotFileParser()
    rules.parse(robots.text.splitlines() if robots.ok else [])

    for name, path in PAGES.items():
        url = BASE + quote(path, safe="/:")
        if not rules.can_fetch(USER_AGENT, url):
            print("INTERDIT par robots.txt :", url)
            continue
        page = get(url)
        archive.writestr(f"{name}.html", page.content)
        if not page.ok:
            continue
        soup = BeautifulSoup(page.content, "lxml")
        if name == "categorie":
            print("  joueurs sur la page :", len(soup.select("#mw-pages li a")))
            link = soup.find("a", string="page suivante")
            if link:
                next_url = urljoin(BASE, link["href"])
                print("  page suivante :", next_url)
                print("  autorisée par robots.txt :", rules.can_fetch(USER_AGENT, next_url))
            else:
                print("  pas de lien « page suivante »")
        else:
            infobox = soup.select_one("[class*=infobox]")
            print("  infobox :", "oui" if infobox else "non")

print("\nFichier à envoyer :", out)
