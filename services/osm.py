"""Commerces lus dans commerces.json (données OpenStreetMap) et calcul des distances."""
import json
import math
import pathlib
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from config import RAYON

FICHIER = pathlib.Path(__file__).resolve().parent.parent / "commerces.json"
TOUS = json.loads(FICHIER.read_text(encoding="utf-8")) if FICHIER.exists() else []
commerces = {}
quartiers = {}


def appel(url):
    req = Request(url, headers={"User-Agent": "WinNal9a/0.3 (projet etudiant)"})
    with urlopen(req, timeout=5) as r:
        return json.load(r)


def distance(a, b, c, d):
    a, b, c, d = map(math.radians, (a, b, c, d))
    h = math.sin((c - a) / 2) ** 2 + math.cos(a) * math.cos(c) * math.sin((d - b) / 2) ** 2
    return 12742000 * math.asin(math.sqrt(h))


def nom_quartier(lat, lon):
    cle = (round(lat, 3), round(lon, 3))
    if cle not in quartiers:
        try:
            a = appel("https://nominatim.openstreetmap.org/reverse?" + urlencode(
                {"lat": lat, "lon": lon, "format": "jsonv2", "zoom": 14, "accept-language": "fr"}))["address"]
            quartiers[cle] = next(a[k] for k in ("neighbourhood", "suburb", "village", "town", "city") if k in a)
        except (OSError, KeyError, ValueError, StopIteration):
            return "Votre zone"
    return quartiers[cle]


def autour(lat, lon):
    liste = [c for c in TOUS if distance(lat, lon, c["lat"], c["lon"]) <= RAYON]
    for c in liste:
        commerces[c["id"]] = c
    return nom_quartier(lat, lon), liste
