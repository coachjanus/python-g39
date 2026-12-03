from flask import Blueprint, Flask
from dotenv import load_dotenv
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS


# import flask_project
from flask_project.config import Config
from flask_project.extensions import db, migrate, jwt, cors

from flask_project import pages
# blog_bp = Blueprint('blog', __name__)

from flask_project.routes.blog import blog_bp

def create_app():
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(Config)
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    cors.init_app(app, resources={r"/*": {"origins": "*"}})
    
    app.register_blueprint(pages.bp)
    # app.register_blueprint(blog_bp)


    return app

def main() -> None:
    create_app().run(debug=True)
