"""Tests for AI service and endpoints."""

import pytest


class TestAIStatus:
    """Tests for AI service status."""

    def test_ai_status(self, client):
        """Test AI status endpoint."""
        response = client.get("/api/ai/status")
        assert response.status_code == 200
        data = response.get_json()
        assert "ai_enabled" in data
        assert "engine" in data
        assert "features" in data
        assert "summarize" in data["features"]


class TestAISummarize:
    """Tests for AI summarization."""

    def test_summarize_note(self, client, auth_headers, sample_note):
        """Test AI summarization of a note."""
        response = client.post(f"/api/ai/summarize/{sample_note['id']}", headers=auth_headers)
        assert response.status_code == 200
        data = response.get_json()
        assert "summary" in data
        assert len(data["summary"]) > 0
        assert "engine" in data

    def test_summarize_short_note(self, client, auth_headers):
        """Test summarization of a short note fails."""
        # Create a very short note
        note_resp = client.post(
            "/api/notes",
            json={"title": "Short", "content": "Hi"},
            headers=auth_headers,
        )
        note_id = note_resp.get_json()["note"]["id"]

        response = client.post(f"/api/ai/summarize/{note_id}", headers=auth_headers)
        assert response.status_code == 400

    def test_summarize_nonexistent_note(self, client, auth_headers):
        """Test summarization of non-existent note fails."""
        response = client.post("/api/ai/summarize/99999", headers=auth_headers)
        assert response.status_code == 404


class TestAIKeywords:
    """Tests for AI keyword extraction."""

    def test_extract_keywords(self, client, auth_headers, sample_note):
        """Test keyword extraction from a note."""
        response = client.post(f"/api/ai/keywords/{sample_note['id']}", headers=auth_headers)
        assert response.status_code == 200
        data = response.get_json()
        assert "keywords" in data
        assert isinstance(data["keywords"], list)


class TestAISuggestTags:
    """Tests for AI tag suggestions."""

    def test_suggest_tags(self, client, auth_headers, sample_note):
        """Test tag suggestion for a note."""
        response = client.post(f"/api/ai/suggest-tags/{sample_note['id']}", headers=auth_headers)
        assert response.status_code == 200
        data = response.get_json()
        assert "suggested_tags" in data
        assert isinstance(data["suggested_tags"], list)


class TestAIImprove:
    """Tests for AI writing improvement."""

    def test_improve_writing(self, client, auth_headers):
        """Test writing improvement suggestions."""
        # Create a note with some content
        note_resp = client.post(
            "/api/notes",
            json={
                "title": "Long Note",
                "content": "This is a sentence that is intentionally written to be very long and contains many words so that it exceeds the forty word threshold that the system uses to detect overly long sentences and suggest breaking them into shorter ones for better readability and clarity of the text being written by the user of this application today.",
            },
            headers=auth_headers,
        )
        note_id = note_resp.get_json()["note"]["id"]

        response = client.post(f"/api/ai/improve/{note_id}", headers=auth_headers)
        assert response.status_code == 200
        data = response.get_json()
        assert "suggestions" in data
        assert isinstance(data["suggestions"], list)
        assert len(data["suggestions"]) > 0


class TestAIServiceLocal:
    """Unit tests for the local AI service (demo mode)."""

    def test_local_summarize(self, app):
        """Test local summarization algorithm."""
        from app.services.ai_service import AIService

        service = AIService()
        content = (
            "Machine learning is a subset of artificial intelligence. "
            "It enables systems to learn from data. "
            "Deep learning is a specialized form of machine learning. "
            "Neural networks are inspired by the human brain. "
            "These technologies are transforming industries worldwide."
        )
        summary = service._local_summarize("AI", content)
        assert len(summary) > 0
        assert len(summary) < len(content)

    def test_local_keywords(self, app):
        """Test local keyword extraction."""
        from app.services.ai_service import AIService

        service = AIService()
        content = "Python is a programming language. Python is widely used. Flask is a Python framework."
        keywords = service._local_keywords(content, 5)
        assert len(keywords) > 0
        assert "python" in keywords

    def test_local_tags(self, app):
        """Test local tag suggestion."""
        from app.services.ai_service import AIService

        service = AIService()
        content = "Docker containers package applications. Kubernetes orchestrates containers. Cloud deployment with containers."
        tags = service._local_tags(content)
        assert len(tags) > 0
        assert len(tags) <= 5

    def test_local_improve_long_sentence(self, app):
        """Test local writing improvement detects long sentences."""
        from app.services.ai_service import AIService

        service = AIService()
        long_text = (
            "This is a sentence that goes on for a very long time without any punctuation "
            "and contains way too many words to be considered good writing because it "
            "exceeds the forty word threshold that we have set for detecting overly "
            "long sentences that should probably be broken up into smaller more manageable "
            "pieces for the sake of readability and clarity."
        )
        suggestions = service._local_improve(long_text)
        assert any("long" in s.lower() or "shorter" in s.lower() or "40" in s for s in suggestions)
