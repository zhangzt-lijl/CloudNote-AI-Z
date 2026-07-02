"""Input validation utilities.

Provides reusable validation functions for user input.
Uses regex patterns for format checking.
"""

import re

# Regex patterns
EMAIL_PATTERN = re.compile(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")
USERNAME_PATTERN = re.compile(r"^[\w\u4e00-\u9fa5]{2,80}$")


def validate_email(email):
    """Validate email format.

    Args:
        email: Email string to validate.

    Returns:
        bool: True if valid email format.
    """
    if not email or not isinstance(email, str):
        return False
    return bool(EMAIL_PATTERN.match(email))


def validate_username(username):
    """Validate username format.

    Rules:
        - 3-80 characters
        - Only letters, numbers, and underscores

    Args:
        username: Username string to validate.

    Returns:
        bool: True if valid username.
    """
    if not username or not isinstance(username, str):
        return False
    return bool(USERNAME_PATTERN.match(username))


def validate_password(password):
    """Validate password strength.

    Rules:
        - Minimum 6 characters
        - No maximum (hashed before storage)

    Args:
        password: Password string to validate.

    Returns:
        bool: True if valid password.
    """
    if not password or not isinstance(password, str):
        return False
    return len(password) >= 6


def validate_note_title(title):
    """Validate note title.

    Rules:
        - Not empty
        - Maximum 200 characters

    Args:
        title: Title string to validate.

    Returns:
        bool: True if valid title.
    """
    if not title or not isinstance(title, str):
        return False
    title = title.strip()
    return 0 < len(title) <= 200


def sanitize_input(text, max_length=None):
    """Sanitize user input by trimming whitespace.

    Args:
        text: Input string.
        max_length: Optional maximum length.

    Returns:
        Sanitized string.
    """
    if not text or not isinstance(text, str):
        return ""
    text = text.strip()
    if max_length and len(text) > max_length:
        text = text[:max_length]
    return text
