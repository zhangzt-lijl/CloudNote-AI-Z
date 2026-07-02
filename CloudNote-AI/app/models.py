"""Database models for CloudNote-AI.

Defines User, Note, and Tag models with relationships.
Uses SQLAlchemy ORM with SQLite (configurable to PostgreSQL/MySQL).
"""

from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

# Association table for many-to-many relationship between Notes and Tags
note_tags = db.Table(
    "note_tags",
    db.Column("note_id", db.Integer, db.ForeignKey("notes.id"), primary_key=True),
    db.Column("tag_id", db.Integer, db.ForeignKey("tags.id"), primary_key=True),
)


class User(db.Model):
    """User model with secure password hashing.

    Attributes:
        id: Primary key.
        username: Unique username (3-80 chars).
        email: Unique email address.
        password_hash: Bcrypt hashed password (never store plaintext).
        created_at: Account creation timestamp.
        notes: Relationship to user's notes.
    """

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    last_login = db.Column(db.DateTime, nullable=True)

    notes = db.relationship("Note", backref="author", lazy="dynamic", cascade="all, delete-orphan")

    def set_password(self, password):
        """Hash and store the password."""
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """Verify password against stored hash."""
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        """Serialize user to dictionary (excludes sensitive data)."""
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "last_login": self.last_login.isoformat() if self.last_login else None,
        }


class Note(db.Model):
    """Note model with tagging support.

    Attributes:
        id: Primary key.
        title: Note title (max 200 chars).
        content: Note body content (Text type, no length limit).
        user_id: Foreign key to User.
        created_at: Creation timestamp.
        updated_at: Last modification timestamp.
        is_pinned: Whether the note is pinned to top.
        tags: Many-to-many relationship with Tag.
    """

    __tablename__ = "notes"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False, default="")
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(
        db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )
    is_pinned = db.Column(db.Boolean, default=False, nullable=False)

    tags = db.relationship("Tag", secondary=note_tags, backref="notes", lazy="dynamic")

    def to_dict(self, include_tags=True):
        """Serialize note to dictionary.

        Args:
            include_tags: Whether to include tag information.
        """
        data = {
            "id": self.id,
            "title": self.title,
            "content": self.content,
            "user_id": self.user_id,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
            "is_pinned": self.is_pinned,
        }
        if include_tags:
            data["tags"] = [tag.to_dict() for tag in self.tags]
        return data


class Tag(db.Model):
    """Tag model for categorizing notes.

    Attributes:
        id: Primary key.
        name: Unique tag name (max 50 chars).
        user_id: Foreign key to User (tags are user-scoped).
        created_at: Creation timestamp.
    """

    __tablename__ = "tags"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    __table_args__ = (db.UniqueConstraint("name", "user_id", name="uq_tag_user"),)

    def to_dict(self):
        """Serialize tag to dictionary."""
        return {"id": self.id, "name": self.name, "created_at": self.created_at.isoformat()}
