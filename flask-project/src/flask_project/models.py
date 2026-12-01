# 
import datetime
from tabnanny import check

from werkzeug.security import generate_password_hash, check_password_hash
from flask_project.extensions import db


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)

    posts = db.relationship("Post", backref="author", lazy=True)

    def set_password(self, password: str):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)
    
    

class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(50), default="Загальне")
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(datetime.timezone.utc))
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)