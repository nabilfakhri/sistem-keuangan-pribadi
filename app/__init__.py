from flask import Flask, render_template

from . import db
from .config import Config


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)

    db.init_app(app)

    @app.route("/")
    def index():
        return render_template("index.html")

    return app
