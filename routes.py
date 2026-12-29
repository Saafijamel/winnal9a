import time

from flask import Blueprint, jsonify, request

import config
import database
from services import osm

api = Blueprint("api", __name__, url_prefix="/api")
derniers = {}  # anti-spam simple


@api.get("/commerces")
def api_commerces():
    lat, lon = request.args.get("lat", type=float), request.args.get("lon", type=float)
    produit = request.args.get("produit")
    if lat is None or lon is None or not (30 <= lat <= 38 and 7 <= lon <= 12) or produit not in config.PRODUITS:
        return jsonify(erreur="Position hors de Tunisie ou produit inconnu."), 400
    try:
        quartier, liste = osm.autour(lat, lon)
    except (OSError, KeyError, ValueError):
        return jsonify(erreur="Carte indisponible, réessayez dans une minute."), 502
    etats = database.etats_recents(produit)
    for c in database.commerces_ajoutes():
        if osm.distance(lat, lon, c["lat"], c["lon"]) <= config.RAYON:
            osm.commerces[c["id"]] = c
            liste = liste + [c]
    res = []
    for c in liste:
        etat, quand = etats.get(c["id"], (None, None))
        res.append({**c, "m": round(osm.distance(lat, lon, c["lat"], c["lon"])), "etat": etat,
                    "min": int((time.time() - quand) // 60) if quand else None})
    res.sort(key=lambda c: ({"dispo": 0, None: 1, "fini": 2}[c["etat"]], c["m"]))
    return jsonify(quartier=quartier, commerces=res[:30])


@api.post("/signaler")
def signaler():
    d = request.get_json(silent=True) or {}
    c = osm.commerces.get(str(d.get("commerce")))
    try:
        loin = osm.distance(float(d["lat"]), float(d["lon"]), c["lat"], c["lon"]) > config.PROCHE
    except (KeyError, TypeError, ValueError):
        return jsonify(erreur="Actualisez la page puis réessayez."), 400
    if d.get("produit") not in config.PRODUITS or d.get("etat") not in ("dispo", "fini"):
        return jsonify(erreur="Signalement invalide."), 400
    if loin:
        return jsonify(erreur="Vous devez être près du commerce pour signaler."), 403
    if time.time() - derniers.get(request.remote_addr, 0) < 30:
        return jsonify(erreur="Attendez 30 secondes."), 429
    derniers[request.remote_addr] = time.time()
    database.ajouter(c["id"], d["produit"], d["etat"])
    return jsonify(ok=True)


@api.get("/compteur")
def compteur():
    return jsonify(n=database.nombre_recents())


@api.post("/commerce")
def nouveau_commerce():
    d = request.get_json(silent=True) or {}
    nom = " ".join(str(d.get("nom", "")).split())[:60]
    try:
        lat, lon = float(d["lat"]), float(d["lon"])
    except (KeyError, TypeError, ValueError):
        return jsonify(erreur="Position manquante."), 400
    if len(nom) < 2 or not (30 <= lat <= 38 and 7 <= lon <= 12):
        return jsonify(erreur="Nom ou position invalide."), 400
    cle = ("commerce", request.remote_addr)
    if time.time() - derniers.get(cle, 0) < 30:
        return jsonify(erreur="Attendez 30 secondes."), 429
    derniers[cle] = time.time()
    database.ajouter_commerce(nom, lat, lon)
    return jsonify(ok=True)
