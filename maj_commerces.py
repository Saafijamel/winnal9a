"""Télécharge les épiceries de Tunisie depuis OpenStreetMap. Lancer : python maj_commerces.py"""
import json
import pathlib
from urllib.parse import urlencode
from urllib.request import Request, urlopen

REQUETE = ('[out:json][timeout:180];area["ISO3166-1"="TN"][admin_level=2]->.t;'
           'nwr["shop"~"^(convenience|supermarket|grocery|general)$"](area.t);out center;')

req = Request("https://overpass-api.de/api/interpreter", data=urlencode({"data": REQUETE}).encode(),
              headers={"User-Agent": "WinNal9a/0.3 (projet etudiant)"})
with urlopen(req, timeout=200) as r:
    elements = json.load(r)["elements"]

liste = []
for e in elements:
    p, tags = e.get("center", e), e.get("tags", {})
    liste.append({"id": f'{e["type"]}{e["id"]}', "nom": tags.get("name") or "Épicerie sans nom",
                  "rue": tags.get("addr:street", ""), "lat": p["lat"], "lon": p["lon"]})

if not liste:
    raise SystemExit("Aucun commerce reçu : ancien fichier conservé. Réessayez plus tard.")
pathlib.Path(__file__).with_name("commerces.json").write_text(
    json.dumps(liste, ensure_ascii=False), encoding="utf-8")
print(len(liste), "commerces enregistrés dans commerces.json")
