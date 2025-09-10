import pytest
import asyncio
from fastapi.testclient import TestClient
from backend.main import app

# Test client
client = TestClient(app)

class TestHealthEndpoints:
    def test_health_check(self):
        response = client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert "services" in data

    def test_api_info(self):
        response = client.get("/api/v1/info")
        assert response.status_code == 200
        data = response.json()
        assert "name" in data
        assert "version" in data

class TestTextSummarization:
    def test_summarize_text(self):
        payload = {
            "text": "This is a sample text for testing summarization. It contains multiple sentences to test the summarization functionality.",
            "max_length": 100,
            "min_length": 20,
            "summary_type": "abstractive"
        }
        response = client.post("/api/v1/summarize", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert "summary" in data
        assert "original_length" in data
        assert "summary_length" in data

    def test_summarize_empty_text(self):
        payload = {
            "text": "",
            "max_length": 100,
            "min_length": 20
        }
        response = client.post("/api/v1/summarize", json=payload)
        assert response.status_code == 422  # Validation error

class TestDocumentQA:
    def test_upload_document(self):
        payload = {
            "file_content": "VGhpcyBpcyBhIHNhbXBsZSBkb2N1bWVudCBmb3IgdGVzdGluZy4=",  # Base64 encoded "This is a sample document for testing."
            "file_type": "txt",
            "filename": "test.txt"
        }
        response = client.post("/api/v1/documents/upload", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert "id" in data
        assert data["filename"] == "test.txt"
        return data["id"]

    def test_list_documents(self):
        response = client.get("/api/v1/documents")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    def test_ask_question(self):
        # First upload a document
        doc_id = self.test_upload_document()
        
        # Then ask a question
        payload = {
            "question": "What is this document about?",
            "max_results": 5
        }
        response = client.post("/api/v1/documents/qa", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert "answer" in data
        assert "confidence_score" in data

class TestLearningPath:
    def test_generate_learning_path(self):
        payload = {
            "topic": "Python Programming",
            "skill_level": "beginner",
            "time_commitment": 10,
            "learning_style": "mixed",
            "goals": ["Build web applications"]
        }
        response = client.post("/api/v1/learning-path", json=payload)
        assert response.status_code == 200
        data = response.json()
        assert "topic" in data
        assert "steps" in data
        assert len(data["steps"]) > 0

    def test_learning_recommendations(self):
        params = {
            "topic": "Python Programming",
            "completed_steps": [1, 2]
        }
        response = client.post("/api/v1/learning-path/recommendations", params=params)
        assert response.status_code == 200
        data = response.json()
        assert "recommendations" in data

if __name__ == "__main__":
    pytest.main([__file__, "-v"])