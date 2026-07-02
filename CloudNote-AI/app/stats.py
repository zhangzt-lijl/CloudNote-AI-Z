"""Statistics blueprint.

Provides dashboard analytics: note counts, tag distribution,
writing activity timeline, and productivity insights.
"""

from datetime import datetime, timedelta
from collections import Counter
from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy import func

from app.models import db, Note, Tag

stats_bp = Blueprint("stats", __name__)


@stats_bp.route("/overview", methods=["GET"])
@jwt_required()
def overview():
    """Get an overview of the user's note statistics.

    Returns:
        total_notes: Total number of notes.
        total_tags: Total number of tags.
        pinned_notes: Number of pinned notes.
        total_words: Total word count across all notes.
        avg_words_per_note: Average words per note.
        this_month_notes: Notes created this month.
    """
    current_user_id = int(get_jwt_identity())

    total_notes = Note.query.filter_by(user_id=current_user_id).count()
    total_tags = Tag.query.filter_by(user_id=current_user_id).count()
    pinned_notes = Note.query.filter_by(user_id=current_user_id, is_pinned=True).count()

    # Calculate total words
    notes = Note.query.filter_by(user_id=current_user_id).all()
    total_words = sum(len(n.content.split()) for n in notes)
    avg_words = round(total_words / total_notes, 1) if total_notes > 0 else 0

    # This month's notes
    now = datetime.utcnow()
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    this_month = Note.query.filter(
        Note.user_id == current_user_id, Note.created_at >= month_start
    ).count()

    return jsonify(
        {
            "total_notes": total_notes,
            "total_tags": total_tags,
            "pinned_notes": pinned_notes,
            "total_words": total_words,
            "avg_words_per_note": avg_words,
            "this_month_notes": this_month,
        }
    )


@stats_bp.route("/tags", methods=["GET"])
@jwt_required()
def tag_distribution():
    """Get the distribution of notes across tags.

    Returns:
        200: List of tags with their note counts, sorted by count desc.
    """
    current_user_id = int(get_jwt_identity())

    tags = Tag.query.filter_by(user_id=current_user_id).all()
    result = []

    for tag in tags:
        count = tag.notes.count()
        result.append({"tag": tag.name, "count": count})

    result.sort(key=lambda x: x["count"], reverse=True)

    return jsonify({"tags": result})


@stats_bp.route("/activity", methods=["GET"])
@jwt_required()
def activity_timeline():
    """Get the user's writing activity for the last 30 days.

    Query Parameters:
        days: Number of days to look back (default 30, max 90).

    Returns:
        200: List of {date, count} entries for each day.
    """
    current_user_id = int(get_jwt_identity())
    days = min(request.args.get("days", 30, type=int), 90)

    end_date = datetime.utcnow()
    start_date = end_date - timedelta(days=days)

    notes = Note.query.filter(
        Note.user_id == current_user_id,
        Note.created_at >= start_date,
    ).all()

    # Group by date
    date_counts = Counter()
    for note in notes:
        date_key = note.created_at.strftime("%Y-%m-%d")
        date_counts[date_key] += 1

    # Fill in missing dates
    result = []
    current = start_date
    while current <= end_date:
        date_key = current.strftime("%Y-%m-%d")
        result.append({"date": date_key, "count": date_counts.get(date_key, 0)})
        current += timedelta(days=1)

    return jsonify({"activity": result, "total_days": len(result)})
