import importlib

import pytest
from fastapi.testclient import TestClient

from app.config.config import Settings
from app.utils.custom_logger import DocumentIntelligenceLogger


@pytest.fixture
def client(tmp_path, monkeypatch):
    """Handle client."""
    settings = Settings(storage_dir=tmp_path, groq_api_key="test", huggingface_token="test")
    main = importlib.import_module("app.main")
    monkeypatch.setattr(
        main,
        "DocumentIntelligenceLogger",
        lambda: DocumentIntelligenceLogger(tmp_path / "logs"),
    )
    with TestClient(main.create_app(settings)) as test_client:
        yield test_client


def test_docs_renders_project_documentation(client):
    """Verify docs renders the project document as documentation."""
    response = client.get("/docs")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")
    assert "DocuMind</h1>" in response.text
    assert "<table>" in response.text
    assert "DOCUMENTATION_TOC" not in response.text
    assert '<details open><summary><a href="#documind">' in response.text
    assert '<a href="#1-executive-summary">Executive Summary</a>' in response.text
    assert '<a href="#9-agentic-rag-workflow">Agentic RAG Workflow</a>' in response.text
    assert "API Reference" in response.text
    assert "swagger-ui" not in response.text


def test_api_reference_keeps_swagger_and_openapi_available(client):
    """Verify api reference keeps swagger and openapi available."""
    response = client.get("/api-reference")

    assert response.status_code == 200
    assert "swagger-ui" in response.text
    assert client.get("/openapi.json").status_code == 200


def test_docs_sanitizes_project_document_html(client, tmp_path, monkeypatch):
    """Verify docs sanitizes project-document HTML."""
    main = importlib.import_module("app.main")
    project_document = tmp_path / "PROJECT_DOCUMENT.md"
    project_document.write_text(
        "# Safe documentation\n\n<script>alert('unsafe')</script>\n\n"
        "[unsafe](javascript:alert(1))",
        encoding="utf-8",
    )
    monkeypatch.setattr(main, "PROJECT_DOCUMENT", project_document)

    response = client.get("/docs")

    assert response.status_code == 200
    assert "<script>" not in response.text
    assert 'href="javascript:' not in response.text
