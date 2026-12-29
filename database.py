"""PostgreSQL si DATABASE_URL est définie (en ligne), sinon SQLite (sur le PC)."""
import os
import sqlite3
import time

import config

URL = os.environ.get("DATABASE_URL")


def executer(sql, valeurs=()):
    if URL:
        import psycopg
        con, sql = psycopg.connect(URL), sql.replace("?", "%s")
    else:
        con = sqlite3.connect(config.DB)
    try:
        cur = con.cursor()
        cur.execute("CREATE TABLE IF NOT EXISTS s"
                    "(commerce TEXT, produit TEXT, etat TEXT, quand DOUBLE PRECISION)")
        cur.execute("CREATE TABLE IF NOT EXISTS commerces"
                    "(id TEXT, nom TEXT, lat DOUBLE PRECISION, lon DOUBLE PRECISION)")
        cur.execute(sql, valeurs)
        lignes = cur.fetchall() if cur.description else []
        con.commit()
        return lignes
    finally:
        con.close()


def etats_recents(produit):
    return {r[0]: r[1:] for r in executer(
        "SELECT commerce, etat, quand FROM s WHERE produit=? AND quand>? ORDER BY quand",
        (produit, time.time() - config.DUREE))}


def ajouter(commerce, produit, etat):
    executer("INSERT INTO s VALUES(?,?,?,?)", (commerce, produit, etat, time.time()))


def nombre_recents():
    return executer("SELECT COUNT(*) FROM s WHERE quand>?", (time.time() - config.DUREE,))[0][0]


def commerces_ajoutes():
    return [{"id": i, "nom": n, "rue": "", "lat": a, "lon": o}
            for i, n, a, o in executer("SELECT id, nom, lat, lon FROM commerces")]


def ajouter_commerce(nom, lat, lon):
    executer("INSERT INTO commerces VALUES(?,?,?,?)", (f"u{time.time_ns()}", nom, lat, lon))
