from flask import Flask, render_template
from werkzeug.middleware.proxy_fix import ProxyFix

import config
from routes import api

app = Flask(__name__)
app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1)
app.register_blueprint(api)


@app.get("/")
def accueil():
    return render_template("index.html", produits=config.PRODUITS)


@app.get("/sw.js")
def sw():  # servi à la racine pour couvrir toute l'application
    return app.send_static_file("sw.js")


if __name__ == "__main__":
    app.run(port=5000)
