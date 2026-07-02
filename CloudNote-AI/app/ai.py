"""AI blueprint.

AI-powered features for notes: summarization, keyword extraction,
smart categorization, and writing suggestions.

Works with OpenAI API. Falls back to a local demo mode when no API key is set,
so the project runs out of the box without any external dependencies.
"""

import re
import os
from collections import Counter
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from app.models import Note
from app.services.ai_service import AIService

ai_bp = Blueprint("ai", __name__)
ai_service = AIService()


@ai_bp.route("/summarize/<int:note_id>", methods=["POST"])
@jwt_required()
def summarize_note(note_id):
    """Generate an AI summary of a note.

    Uses OpenAI API if configured, otherwise uses extractive summarization
    (frequency-based sentence scoring) as a demo fallback.

    Returns:
        200: Summary generated successfully.
        404: Note not found.
    """
    current_user_id = int(get_jwt_identity())
    note = Note.query.filter_by(id=note_id, user_id=current_user_id).first()

    if not note:
        return jsonify({"error": "Not Found", "message": "Note not found"}), 404

    if not note.content or len(note.content.strip()) < 10:
        return jsonify({"error": "Bad Request", "message": "Note content is too short to summarize"}), 400

    summary = ai_service.summarize(note.title, note.content)

    return jsonify({"summary": summary, "note_id": note_id, "engine": ai_service.engine})


@ai_bp.route("/keywords/<int:note_id>", methods=["POST"])
@jwt_required()
def extract_keywords(note_id):
    """Extract keywords from a note.

    Uses TF-based keyword extraction algorithm. If OpenAI is configured,
    enhances results with AI-generated keywords.

    Returns:
        200: Keywords extracted successfully.
        404: Note not found.
    """
    current_user_id = int(get_jwt_identity())
    note = Note.query.filter_by(id=note_id, user_id=current_user_id).first()

    if not note:
        return jsonify({"error": "Not Found", "message": "Note not found"}), 404

    if not note.content or len(note.content.strip()) < 5:
        return jsonify({"error": "Bad Request", "message": "Note content is too short"}), 400

    keywords = ai_service.extract_keywords(note.title, note.content)

    return jsonify({"keywords": keywords, "note_id": note_id, "engine": ai_service.engine})


@ai_bp.route("/suggest-tags/<int:note_id>", methods=["POST"])
@jwt_required()
def suggest_tags(note_id):
    """Suggest tags for a note based on its content.

    Returns:
        200: Tag suggestions generated.
        404: Note not found.
    """
    current_user_id = int(get_jwt_identity())
    note = Note.query.filter_by(id=note_id, user_id=current_user_id).first()

    if not note:
        return jsonify({"error": "Not Found", "message": "Note not found"}), 404

    if not note.content or len(note.content.strip()) < 5:
        return jsonify({"error": "Bad Request", "message": "Note content is too short"}), 400

    suggested_tags = ai_service.suggest_tags(note.title, note.content)

    return jsonify({"suggested_tags": suggested_tags, "note_id": note_id, "engine": ai_service.engine})


@ai_bp.route("/improve/<int:note_id>", methods=["POST"])
@jwt_required()
def improve_writing(note_id):
    """Get AI-powered writing improvement suggestions for a note.

    Returns:
        200: Suggestions generated.
        404: Note not found.
    """
    current_user_id = int(get_jwt_identity())
    note = Note.query.filter_by(id=note_id, user_id=current_user_id).first()

    if not note:
        return jsonify({"error": "Not Found", "message": "Note not found"}), 404

    if not note.content or len(note.content.strip()) < 20:
        return jsonify({"error": "Bad Request", "message": "Note content is too short to improve"}), 400

    suggestions = ai_service.improve_writing(note.content)

    return jsonify({"suggestions": suggestions, "note_id": note_id, "engine": ai_service.engine})


@ai_bp.route("/status", methods=["GET"])
def ai_status():
    """Check the AI service status and available features.

    Returns:
        200: Service status information.
    """
    return jsonify(
        {
            "ai_enabled": ai_service.is_enabled,
            "engine": ai_service.engine,
            "features": [
                "summarize",
                "extract_keywords",
                "suggest_tags",
                "improve_writing",
            ],
            "message": (
                "AI features are powered by OpenAI API."
                if ai_service.is_enabled
                else "Running in demo mode (local algorithms). Set OPENAI_API_KEY for full AI features."
            ),
        }
    )
