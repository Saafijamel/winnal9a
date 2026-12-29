"""Accès à OpenStreetMap et calcul des distances."""
import json
import math
import time
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from config import RAYON

cache, commerces = {}, {}


def appel(url, donnees=None):
    req = Request(url, data=urlencode(donnees).encode() if donnees else None,
                  headers={"User-Agent": "WinNal9a/0.2 (projet etudiant)"})
    with urlopen(req, timeout=8) as r:
        return json.load(r)


def distance(a, b, c, d):
    a, b, c, d = map(math.radians, (a, b, c, d))
    h = math.sin((c - a) / 2) ** 2 + math.cos(a) * math.cos(c) * math.sin((d - b) / 2) ** 2
    return 12742000 * math.asin(math.sqrt(h))


SERVEURS = ["https://overpass-api.de/api/interpreter",
            "https://overpass.private.coffee/api/interpreter",
            "https://overpass.kumi.systems/api/interpreter"]


def chercher(requete):
    """Essaie chaque serveur ; None si aucun ne répond."""
    for url in SERVEURS:
        try:
            return appel(url, {"data": requete})["elements"]
        except (OSError, KeyError, ValueError) as e:
            print("Overpass en échec :", url, e, flush=True)
    return None


def autour(lat, lon):
    """Quartier et commerces autour d'un point, gardés 1 heure en cache."""
    cle = (round(lat, 3), round(lon, 3))
    if cle in cache and time.time() - cache[cle][0] < 3600:
        return cache[cle][1:]
    q = (f'[out:json][timeout:20];nwr["shop"~"^(convenience|supermarket|grocery|general)$"]'
         f"(around:{RAYON},{lat},{lon});out center 80;")
    liste = []
    elements = chercher(q)
    for e in elements or []:
        p = e.get("center", e)
        tags = e.get("tags", {})
        c = {"id": f'{e["type"]}{e["id"]}', "nom": tags.get("name") or "Épicerie sans nom",
             "rue": tags.get("addr:street", ""), "lat": p["lat"], "lon": p["lon"]}
        commerces[c["id"]] = c
        liste.append(c)
    try:
        a = appel("https://nominatim.openstreetmap.org/reverse?" + urlencode(
            {"lat": lat, "lon": lon, "format": "jsonv2", "zoom": 14, "accept-language": "fr"}))["address"]
        quartier = next((a[k] for k in ("neighbourhood", "suburb", "town", "city") if k in a), "Votre zone")
    except (OSError, KeyError, ValueError):
        quartier = "Votre zone"
    if elements is None:  # rien à garder en cache : on réessaiera
        return "الخريطة موش متاحة توا / carte indisponible", liste
    cache[cle] = (time.time(), quartier, liste)
    return quartier, liste
