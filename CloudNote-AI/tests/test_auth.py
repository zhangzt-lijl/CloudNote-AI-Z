"""Tests for authentication endpoints."""

import pytest


class TestRegistration:
    """Tests for user registration."""

    def test_register_success(self, client):
        """Test successful user registration."""
        response = client.post(
            "/api/auth/register",
            json={"username": "newuser", "email": "new@test.com", "password": "password123"},
        )
        assert response.status_code == 201
        data = response.get_json()
        assert data["message"] == "User registered successfully"
        assert "access_token" in data
        assert "refresh_token" in data
        assert data["user"]["username"] == "newuser"
        assert data["user"]["email"] == "new@test.com"

    def test_register_duplicate_username(self, client, auth_token):
        """Test registration with existing username fails."""
        response = client.post(
            "/api/auth/register",
            json={"username": "testuser", "email": "other@test.com", "password": "password123"},
        )
        assert response.status_code == 409

    def test_register_duplicate_email(self, client, auth_token):
        """Test registration with existing email fails."""
        response = client.post(
            "/api/auth/register",
            json={"username": "otheruser", "email": "test@test.com", "password": "password123"},
        )
        assert response.status_code == 409

    def test_register_short_password(self, client):
        """Test registration with short password fails."""
        response = client.post(
            "/api/auth/register",
            json={"username": "user2", "email": "user2@test.com", "password": "12345"},
        )
        assert response.status_code == 400

    def test_register_invalid_email(self, client):
        """Test registration with invalid email fails."""
        response = client.post(
            "/api/auth/register",
            json={"username": "user3", "email": "invalid-email", "password": "password123"},
        )
        assert response.status_code == 400

    def test_register_missing_fields(self, client):
        """Test registration with missing fields fails."""
        response = client.post(
            "/api/auth/register",
            json={"username": "user4"},
        )
        assert response.status_code == 400


class TestLogin:
    """Tests for user login."""

    def test_login_success(self, client, auth_token):
        """Test successful login."""
        response = client.post(
            "/api/auth/login",
            json={"email": "test@test.com", "password": "password123"},
        )
        assert response.status_code == 200
        data = response.get_json()
        assert "access_token" in data
        assert data["user"]["email"] == "test@test.com"

    def test_login_wrong_password(self, client, auth_token):
        """Test login with wrong password fails."""
        response = client.post(
            "/api/auth/login",
            json={"email": "test@test.com", "password": "wrongpassword"},
        )
        assert response.status_code == 401

    def test_login_nonexistent_email(self, client):
        """Test login with non-existent email fails."""
        response = client.post(
            "/api/auth/login",
            json={"email": "nobody@test.com", "password": "password123"},
        )
        assert response.status_code == 401

    def test_login_missing_fields(self, client):
        """Test login with missing fields fails."""
        response = client.post("/api/auth/login", json={"email": "test@test.com"})
        assert response.status_code == 400


class TestProfile:
    """Tests for profile endpoints."""

    def test_get_profile(self, client, auth_headers):
        """Test getting user profile."""
        response = client.get("/api/auth/me", headers=auth_headers)
        assert response.status_code == 200
        assert response.get_json()["user"]["username"] == "testuser"

    def test_get_profile_no_auth(self, client):
        """Test getting profile without auth fails."""
        response = client.get("/api/auth/me")
        assert response.status_code == 401

    def test_update_profile(self, client, auth_headers):
        """Test updating user profile."""
        response = client.put(
            "/api/auth/me",
            json={"username": "updateduser"},
            headers=auth_headers,
        )
        assert response.status_code == 200
        assert response.get_json()["user"]["username"] == "updateduser"

    def test_change_password(self, client, auth_headers):
        """Test changing password."""
        response = client.post(
            "/api/auth/change-password",
            json={"old_password": "password123", "new_password": "newpassword456"},
            headers=auth_headers,
        )
        assert response.status_code == 200

    def test_change_password_wrong_old(self, client, auth_headers):
        """Test changing password with wrong old password fails."""
        response = client.post(
            "/api/auth/change-password",
            json={"old_password": "wrong", "new_password": "newpassword456"},
            headers=auth_headers,
        )
        assert response.status_code == 401
