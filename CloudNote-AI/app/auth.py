"""Authentication blueprint.

Handles user registration, login, token refresh, and profile management.
Uses JWT for stateless authentication.
"""

from datetime import datetime
from flask import Blueprint, request, jsonify, g
from flask_jwt_extended import (
    jwt_required,
    create_access_token,
    create_refresh_token,
    get_jwt_identity,
)
from werkzeug.security import generate_password_hash

from app.models import db, User
from app.utils.validators import validate_email, validate_password, validate_username

auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["POST"])
def register():
    """Register a new user account.

    Request JSON:
        username: 3-80 characters, alphanumeric and underscores.
        email: Valid email format.
        password: Minimum 6 characters.

    Returns:
        201: User created successfully with access and refresh tokens.
        400: Validation error.
        409: Username or email already exists.
    """
    data = request.get_json()
    if not data:
        return jsonify({"error": "Bad Request", "message": "Request body is required"}), 400

    username = data.get("username", "").strip()
    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    # Validation
    errors = {}
    if not validate_username(username):
        errors["username"] = "Username must be 3-80 characters (letters, numbers, underscores)"
    if not validate_email(email):
        errors["email"] = "Invalid email format"
    if not validate_password(password):
        errors["password"] = "Password must be at least 6 characters"

    if errors:
        return jsonify({"error": "Validation Error", "details": errors}), 400

    # Check for existing user
    if User.query.filter_by(username=username).first():
        return jsonify({"error": "Conflict", "message": "Username already exists"}), 409
    if User.query.filter_by(email=email).first():
        return jsonify({"error": "Conflict", "message": "Email already registered"}), 409

    # Create user
    user = User(username=username, email=email)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()

    # Generate tokens
    access_token = create_access_token(identity=str(user.id))
    refresh_token = create_refresh_token(identity=str(user.id))

    return (
        jsonify(
            {
                "message": "User registered successfully",
                "user": user.to_dict(),
                "access_token": access_token,
                "refresh_token": refresh_token,
            }
        ),
        201,
    )


@auth_bp.route("/login", methods=["POST"])
def login():
    """Authenticate user and return JWT tokens.

    Request JSON:
        email: User's email address.
        password: User's password.

    Returns:
        200: Login successful with tokens.
        401: Invalid credentials.
    """
    data = request.get_json()
    if not data:
        return jsonify({"error": "Bad Request", "message": "Request body is required"}), 400

    email = data.get("email", "").strip().lower()
    password = data.get("password", "")

    if not email or not password:
        return jsonify({"error": "Bad Request", "message": "Email and password are required"}), 400

    user = User.query.filter_by(email=email).first()

    if not user or not user.check_password(password):
        return jsonify({"error": "Unauthorized", "message": "Invalid email or password"}), 401

    # Update last login
    user.last_login = datetime.utcnow()
    db.session.commit()

    access_token = create_access_token(identity=str(user.id))
    refresh_token = create_refresh_token(identity=str(user.id))

    return jsonify(
        {
            "message": "Login successful",
            "user": user.to_dict(),
            "access_token": access_token,
            "refresh_token": refresh_token,
        }
    )


@auth_bp.route("/refresh", methods=["POST"])
@jwt_required(refresh=True)
def refresh():
    """Refresh the access token using a valid refresh token.

    Returns:
        200: New access token.
        401: Invalid or expired refresh token.
    """
    current_user_id = get_jwt_identity()
    access_token = create_access_token(identity=current_user_id)

    return jsonify({"access_token": access_token})


@auth_bp.route("/me", methods=["GET"])
@jwt_required()
def get_profile():
    """Get the current user's profile information.

    Returns:
        200: User profile data.
        401: Not authenticated.
    """
    current_user_id = get_jwt_identity()
    user = User.query.get(int(current_user_id))

    if not user:
        return jsonify({"error": "Not Found", "message": "User not found"}), 404

    return jsonify({"user": user.to_dict()})


@auth_bp.route("/me", methods=["PUT"])
@jwt_required()
def update_profile():
    """Update the current user's profile.

    Request JSON (all optional):
        username: New username.
        email: New email.

    Returns:
        200: Profile updated successfully.
        400: Validation error.
        409: Username or email already taken.
    """
    current_user_id = get_jwt_identity()
    user = User.query.get(int(current_user_id))

    if not user:
        return jsonify({"error": "Not Found", "message": "User not found"}), 404

    data = request.get_json()
    if not data:
        return jsonify({"error": "Bad Request", "message": "Request body is required"}), 400

    errors = {}

    if "username" in data:
        new_username = data["username"].strip()
        if not validate_username(new_username):
            errors["username"] = "Invalid username format"
        elif User.query.filter(User.username == new_username, User.id != user.id).first():
            errors["username"] = "Username already taken"
        else:
            user.username = new_username

    if "email" in data:
        new_email = data["email"].strip().lower()
        if not validate_email(new_email):
            errors["email"] = "Invalid email format"
        elif User.query.filter(User.email == new_email, User.id != user.id).first():
            errors["email"] = "Email already registered"
        else:
            user.email = new_email

    if errors:
        return jsonify({"error": "Validation Error", "details": errors}), 400

    db.session.commit()

    return jsonify({"message": "Profile updated", "user": user.to_dict()})


@auth_bp.route("/change-password", methods=["POST"])
@jwt_required()
def change_password():
    """Change the current user's password.

    Request JSON:
        old_password: Current password.
        new_password: New password (min 6 chars).

    Returns:
        200: Password changed successfully.
        400: Validation error.
        401: Old password incorrect.
    """
    current_user_id = get_jwt_identity()
    user = User.query.get(int(current_user_id))

    data = request.get_json()
    old_password = data.get("old_password", "")
    new_password = data.get("new_password", "")

    if not user.check_password(old_password):
        return jsonify({"error": "Unauthorized", "message": "Old password is incorrect"}), 401

    if not validate_password(new_password):
        return (
            jsonify(
                {
                    "error": "Validation Error",
                    "details": {"new_password": "Password must be at least 6 characters"},
                }
            ),
            400,
        )

    user.set_password(new_password)
    db.session.commit()

    return jsonify({"message": "Password changed successfully"})
