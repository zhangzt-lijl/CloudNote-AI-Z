"""Notes blueprint.

Full CRUD operations for notes with tagging, search, and pagination.
All endpoints require JWT authentication.
"""

from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy import or_

from app.models import db, Note, Tag

notes_bp = Blueprint("notes", __name__)


@notes_bp.route("", methods=["GET"])
@jwt_required()
def list_notes():
    """List the current user's notes with optional filtering and pagination.

    Query Parameters:
        page: Page number (default 1).
        per_page: Items per page (default 10, max 50).
        search: Search query for title and content.
        tag: Filter by tag name.
        pinned_only: If "true", only return pinned notes.

    Returns:
        200: Paginated list of notes.
    """
    current_user_id = int(get_jwt_identity())

    page = request.args.get("page", 1, type=int)
    per_page = min(request.args.get("per_page", 10, type=int), 50)
    search = request.args.get("search", "").strip()
    tag_filter = request.args.get("tag", "").strip()
    pinned_only = request.args.get("pinned_only", "").lower() == "true"

    query = Note.query.filter_by(user_id=current_user_id)

    # Apply search filter
    if search:
        search_pattern = f"%{search}%"
        query = query.filter(
            or_(
                Note.title.ilike(search_pattern),
                Note.content.ilike(search_pattern),
            )
        )

    # Apply tag filter
    if tag_filter:
        query = query.filter(Note.tags.any(Tag.name == tag_filter))

    # Apply pinned filter
    if pinned_only:
        query = query.filter(Note.is_pinned.is_(True))

    # Sort: pinned first, then by updated_at desc
    query = query.order_by(Note.is_pinned.desc(), Note.updated_at.desc())

    # Paginate
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    return jsonify(
        {
            "notes": [note.to_dict() for note in pagination.items],
            "pagination": {
                "page": pagination.page,
                "per_page": pagination.per_page,
                "total": pagination.total,
                "pages": pagination.pages,
                "has_next": pagination.has_next,
                "has_prev": pagination.has_prev,
            },
        }
    )


@notes_bp.route("/<int:note_id>", methods=["GET"])
@jwt_required()
def get_note(note_id):
    """Get a specific note by ID.

    Returns:
        200: Note data.
        404: Note not found or doesn't belong to user.
    """
    current_user_id = int(get_jwt_identity())
    note = Note.query.filter_by(id=note_id, user_id=current_user_id).first()

    if not note:
        return jsonify({"error": "Not Found", "message": "Note not found"}), 404

    return jsonify({"note": note.to_dict()})


@notes_bp.route("", methods=["POST"])
@jwt_required()
def create_note():
    """Create a new note.

    Request JSON:
        title: Note title (required, max 200 chars).
        content: Note body (optional, defaults to empty string).
        tags: List of tag names (optional).
        is_pinned: Whether to pin the note (optional, default False).

    Returns:
        201: Note created successfully.
        400: Validation error.
    """
    current_user_id = int(get_jwt_identity())
    data = request.get_json()

    if not data:
        return jsonify({"error": "Bad Request", "message": "Request body is required"}), 400

    title = data.get("title", "").strip()
    content = data.get("content", "")
    tag_names = data.get("tags", [])
    is_pinned = data.get("is_pinned", False)

    if not title:
        return jsonify({"error": "Validation Error", "details": {"title": "Title is required"}}), 400

    if len(title) > 200:
        return (
            jsonify({"error": "Validation Error", "details": {"title": "Title must be under 200 characters"}}),
            400,
        )

    # Create note
    note = Note(
        title=title,
        content=content,
        user_id=current_user_id,
        is_pinned=bool(is_pinned),
    )
    db.session.add(note)

    # Process tags
    if tag_names and isinstance(tag_names, list):
        for tag_name in tag_names:
            tag_name = tag_name.strip()
            if not tag_name:
                continue
            # Find or create tag
            tag = Tag.query.filter_by(name=tag_name, user_id=current_user_id).first()
            if not tag:
                tag = Tag(name=tag_name, user_id=current_user_id)
                db.session.add(tag)
            note.tags.append(tag)

    db.session.commit()

    return jsonify({"message": "Note created", "note": note.to_dict()}), 201


@notes_bp.route("/<int:note_id>", methods=["PUT"])
@jwt_required()
def update_note(note_id):
    """Update an existing note.

    Request JSON (all optional):
        title: New title.
        content: New content.
        tags: New list of tag names (replaces existing).
        is_pinned: New pin status.

    Returns:
        200: Note updated successfully.
        404: Note not found.
    """
    current_user_id = int(get_jwt_identity())
    note = Note.query.filter_by(id=note_id, user_id=current_user_id).first()

    if not note:
        return jsonify({"error": "Not Found", "message": "Note not found"}), 404

    data = request.get_json()
    if not data:
        return jsonify({"error": "Bad Request", "message": "Request body is required"}), 400

    if "title" in data:
        title = data["title"].strip()
        if not title:
            return jsonify({"error": "Validation Error", "details": {"title": "Title cannot be empty"}}), 400
        note.title = title

    if "content" in data:
        note.content = data["content"]

    if "is_pinned" in data:
        note.is_pinned = bool(data["is_pinned"])

    # Update tags if provided
    if "tags" in data:
        tag_names = data["tags"] if data["tags"] else []
        # Clear existing tags
        note.tags = []
        for tag_name in tag_names:
            tag_name = tag_name.strip()
            if not tag_name:
                continue
            tag = Tag.query.filter_by(name=tag_name, user_id=current_user_id).first()
            if not tag:
                tag = Tag(name=tag_name, user_id=current_user_id)
                db.session.add(tag)
            note.tags.append(tag)

    db.session.commit()

    return jsonify({"message": "Note updated", "note": note.to_dict()})


@notes_bp.route("/<int:note_id>", methods=["DELETE"])
@jwt_required()
def delete_note(note_id):
    """Delete a note.

    Returns:
        200: Note deleted successfully.
        404: Note not found.
    """
    current_user_id = int(get_jwt_identity())
    note = Note.query.filter_by(id=note_id, user_id=current_user_id).first()

    if not note:
        return jsonify({"error": "Not Found", "message": "Note not found"}), 404

    db.session.delete(note)
    db.session.commit()

    return jsonify({"message": "Note deleted", "id": note_id})


@notes_bp.route("/<int:note_id>/pin", methods=["PATCH"])
@jwt_required()
def toggle_pin(note_id):
    """Toggle the pin status of a note.

    Returns:
        200: Pin status toggled.
        404: Note not found.
    """
    current_user_id = int(get_jwt_identity())
    note = Note.query.filter_by(id=note_id, user_id=current_user_id).first()

    if not note:
        return jsonify({"error": "Not Found", "message": "Note not found"}), 404

    note.is_pinned = not note.is_pinned
    db.session.commit()

    return jsonify({"message": "Pin status updated", "note": note.to_dict()})
