import config
from app import app
from services import osm


def test_signalement(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DB", str(tmp_path / "t.db"))
    monkeypatch.setattr(osm, "appel", lambda u, d=None: {"elements": [
        {"type": "node", "id": 1, "lat": 36.8, "lon": 10.18}]} if d else {"address": {"suburb": "Q"}})
    c = app.test_client()
    url = "/api/commerces?lat=36.8&lon=10.18&produit=Sucre"
    assert c.get("/").status_code == 200
    assert c.get(url).json["quartier"] == "Q"
    d = {"lat": 36.8, "lon": 10.18, "commerce": "node1", "produit": "Sucre", "etat": "dispo"}
    assert c.post("/api/signaler", json={**d, "lat": 36.9}).status_code == 403
    assert c.post("/api/signaler", json=d).status_code == 200
    assert c.get(url).json["commerces"][0]["etat"] == "dispo"
    assert c.get("/api/compteur").json["n"] == 1
    assert c.post("/api/commerce", json={"nom": "Chez Ali", "lat": 36.8, "lon": 10.18}).status_code == 200
    assert "Chez Ali" in [x["nom"] for x in c.get(url).json["commerces"]]
