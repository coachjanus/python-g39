from flask import Blueprint, jsonify, request
from flask_project.extensions import db, spec
from flask_project.models import Post
from flask_project.schemas import PostCreateSchema

blog_bp = Blueprint("blog", __name__, url_prefix="/api/posts")

@blog_bp.get("/")
def get_posts():
    page = request.args.get("page", 1, type=int)
    per_page = request.args.get("per_page", 10, type=int)
    category = request.args.get("category")
    query = Post.query.order_by(Post.created_at.desc())
    if category:
        query = query.filter_by(category=category)
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)
    
    return jsonify({
        "items": [
            {
            "id": post.id,
            "title": post.title,
            "excerpt": post.content[:150] + "..." if len(post.content) > 150 else post.content,
            "category": post.category,
            "author": post.author.username,
            "created_at": post.created_at.isoformat()
            }
            for post in pagination.items
        ],
        "total": pagination.total,
        "pages": pagination.pages,
        "current_page": page
        })
    
# --- Детальна інформація про пост ---
@blog_bp.get("/<int:post_id>")
def get_post_detail(post_id: int):
    post = db.get_or_404(Post, post_id)
    return jsonify({
        "id": post.id,
        "title": post.title,
        "content": post.content,
        "category": post.category,
        "author": post.author.username,
        "created_at": post.created_at.isoformat()
    })
    
# --- Створити новий пост ---
@blog_bp.post("/")
def create_post():
    data = request.get_json()
    user_id = 1
    post = Post(
        title=data.get("title"),
        content=data.get("content"),
        category=data.get("category"),
        user_id=user_id
    )
    db.session.add(post)
    db.session.commit()
    return jsonify({"id": post.id, "message": "Статтю опубліковано"}), 201