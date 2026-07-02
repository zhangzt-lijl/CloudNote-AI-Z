"""Tests for notes endpoints."""

import pytest


class TestCreateNote:
    """Tests for note creation."""

    def test_create_note_success(self, client, auth_headers):
        """Test successful note creation."""
        response = client.post(
            "/api/notes",
            json={"title": "My Note", "content": "Note content here", "tags": ["tag1", "tag2"]},
            headers=auth_headers,
        )
        assert response.status_code == 201
        data = response.get_json()
        assert data["note"]["title"] == "My Note"
        assert data["note"]["content"] == "Note content here"
        assert len(data["note"]["tags"]) == 2

    def test_create_note_no_title(self, client, auth_headers):
        """Test note creation without title fails."""
        response = client.post(
            "/api/notes",
            json={"content": "Content without title"},
            headers=auth_headers,
        )
        assert response.status_code == 400

    def test_create_note_no_auth(self, client):
        """Test note creation without auth fails."""
        response = client.post("/api/notes", json={"title": "Test", "content": "Test"})
        assert response.status_code == 401

    def test_create_note_with_pinned(self, client, auth_headers):
        """Test creating a pinned note."""
        response = client.post(
            "/api/notes",
            json={"title": "Pinned Note", "content": "Important", "is_pinned": True},
            headers=auth_headers,
        )
        assert response.status_code == 201
        assert response.get_json()["note"]["is_pinned"] is True

    def test_create_note_empty_tags(self, client, auth_headers):
        """Test note creation with empty tags list."""
        response = client.post(
            "/api/notes",
            json={"title": "No Tags", "content": "Content", "tags": []},
            headers=auth_headers,
        )
        assert response.status_code == 201
        assert len(response.get_json()["note"]["tags"]) == 0


class TestGetNotes:
    """Tests for retrieving notes."""

    def test_list_notes(self, client, auth_headers, sample_note):
        """Test listing notes."""
        response = client.get("/api/notes", headers=auth_headers)
        assert response.status_code == 200
        data = response.get_json()
        assert len(data["notes"]) == 1
        assert data["pagination"]["total"] == 1

    def test_get_single_note(self, client, auth_headers, sample_note):
        """Test getting a single note by ID."""
        response = client.get(f"/api/notes/{sample_note['id']}", headers=auth_headers)
        assert response.status_code == 200
        assert response.get_json()["note"]["title"] == "Test Note"

    def test_get_nonexistent_note(self, client, auth_headers):
        """Test getting a non-existent note returns 404."""
        response = client.get("/api/notes/99999", headers=auth_headers)
        assert response.status_code == 404

    def test_search_notes(self, client, auth_headers, sample_note):
        """Test searching notes by title."""
        response = client.get("/api/notes?search=Test", headers=auth_headers)
        assert response.status_code == 200
        assert len(response.get_json()["notes"]) == 1

    def test_search_notes_no_results(self, client, auth_headers, sample_note):
        """Test searching with no matching results."""
        response = client.get("/api/notes?search=nonexistent", headers=auth_headers)
        assert response.status_code == 200
        assert len(response.get_json()["notes"]) == 0

    def test_filter_by_tag(self, client, auth_headers, sample_note):
        """Test filtering notes by tag."""
        response = client.get("/api/notes?tag=test", headers=auth_headers)
        assert response.status_code == 200
        assert len(response.get_json()["notes"]) == 1

    def test_filter_pinned_only(self, client, auth_headers, sample_note):
        """Test filtering for pinned notes only."""
        response = client.get("/api/notes?pinned_only=true", headers=auth_headers)
        assert response.status_code == 200
        assert len(response.get_json()["notes"]) == 0  # sample_note is not pinned


class TestUpdateNote:
    """Tests for updating notes."""

    def test_update_note_title(self, client, auth_headers, sample_note):
        """Test updating note title."""
        response = client.put(
            f"/api/notes/{sample_note['id']}",
            json={"title": "Updated Title"},
            headers=auth_headers,
        )
        assert response.status_code == 200
        assert response.get_json()["note"]["title"] == "Updated Title"

    def test_update_note_content(self, client, auth_headers, sample_note):
        """Test updating note content."""
        response = client.put(
            f"/api/notes/{sample_note['id']}",
            json={"content": "New content"},
            headers=auth_headers,
        )
        assert response.status_code == 200
        assert response.get_json()["note"]["content"] == "New content"

    def test_update_note_empty_title(self, client, auth_headers, sample_note):
        """Test updating note with empty title fails."""
        response = client.put(
            f"/api/notes/{sample_note['id']}",
            json={"title": ""},
            headers=auth_headers,
        )
        assert response.status_code == 400

    def test_toggle_pin(self, client, auth_headers, sample_note):
        """Test toggling pin status."""
        response = client.patch(f"/api/notes/{sample_note['id']}/pin", headers=auth_headers)
        assert response.status_code == 200
        assert response.get_json()["note"]["is_pinned"] is True


class TestDeleteNote:
    """Tests for deleting notes."""

    def test_delete_note_success(self, client, auth_headers, sample_note):
        """Test successful note deletion."""
        response = client.delete(f"/api/notes/{sample_note['id']}", headers=auth_headers)
        assert response.status_code == 200

        # Verify note is gone
        response = client.get(f"/api/notes/{sample_note['id']}", headers=auth_headers)
        assert response.status_code == 404

    def test_delete_nonexistent_note(self, client, auth_headers):
        """Test deleting non-existent note returns 404."""
        response = client.delete("/api/notes/99999", headers=auth_headers)
        assert response.status_code == 404
