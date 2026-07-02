"""Database initialization script.

Creates all tables and optionally seeds demo data.
Usage: python scripts/init_db.py
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import create_app
from app.models import db, User, Note, Tag
from werkzeug.security import generate_password_hash


def init_database():
    """Create all database tables."""
    app = create_app("development")
    with app.app_context():
        db.create_all()
        print("[OK] Database tables created.")

        # Check if demo user exists
        if User.query.filter_by(email="demo@cloudnote.ai").first():
            print("[SKIP] Demo user already exists.")
            return

        # Create demo user
        demo_user = User(
            username="demo",
            email="demo@cloudnote.ai",
            password_hash=generate_password_hash("demo123456"),
        )
        db.session.add(demo_user)
        db.session.commit()
        print("[OK] Demo user created: demo@cloudnote.ai / demo123456")

        # Create demo tags
        tags = ["学习", "工作", "AI", "Python", "日记"]
        for tag_name in tags:
            tag = Tag(name=tag_name, user_id=demo_user.id)
            db.session.add(tag)
        db.session.commit()
        print(f"[OK] {len(tags)} demo tags created.")

        # Create demo notes
        demo_notes = [
            {
                "title": "Flask 开发笔记",
                "content": (
                    "Flask 是一个轻量级的 Python Web 框架。它使用 WSGI 工具箱和 Jinja2 模板引擎。"
                    "Flask 的核心特性包括：路由系统、请求响应对象、模板引擎、cookie 支持。"
                    "Flask 通过蓝图（Blueprint）来组织应用，使代码更加模块化。"
                    "扩展机制是 Flask 的另一个亮点，社区有大量高质量扩展可用。"
                ),
                "tags": ["Python", "学习"],
                "is_pinned": True,
            },
            {
                "title": "机器学习学习路线",
                "content": (
                    "Machine learning study roadmap: Start with Python and numpy fundamentals. "
                    "Then learn pandas for data manipulation. "
                    "Study scikit-learn for classical ML algorithms. "
                    "Move to deep learning with PyTorch or TensorFlow. "
                    "Practice on Kaggle competitions to build real experience. "
                    "Read research papers to stay current with the field."
                ),
                "tags": ["AI", "学习"],
            },
            {
                "title": "Docker 入门指南",
                "content": (
                    "Docker is a containerization platform. Containers package applications "
                    "with their dependencies for consistent execution across environments. "
                    "Docker images are read-only templates. Containers are running instances "
                    "of images. Dockerfiles define how to build images step by step."
                ),
                "tags": ["Python", "工作"],
            },
        ]

        for note_data in demo_notes:
            tag_names = note_data.pop("tags")
            note = Note(user_id=demo_user.id, **note_data)
            for tag_name in tag_names:
                tag = Tag.query.filter_by(name=tag_name, user_id=demo_user.id).first()
                if tag:
                    note.tags.append(tag)
            db.session.add(note)

        db.session.commit()
        print(f"[OK] {len(demo_notes)} demo notes created.")
        print("\n[DONE] Database initialized successfully!")
        print(f"  Login: demo@cloudnote.ai / demo123456")
        print(f"  Run:   python run.py")


if __name__ == "__main__":
    init_database()
