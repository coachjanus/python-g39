from flask import Flask
from dotenv import load_dotenv
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS


from flask_project.config import Config
from flask_project.extensions import db, migrate, jwt, cors

from flask_project import pages

def create_app():
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(Config)
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    cors.init_app(app, resources={r"/*": {"origins": "*"}})
    
    app.register_blueprint(pages.bp)

    return app

def main() -> None:
    create_app().run(debug=True)
