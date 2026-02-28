"""Tests for DAG visualization endpoints (REST and GraphQL)."""

import pytest
from fastapi.testclient import TestClient

from main import app


client = TestClient(app)


# ---------------------------------------------------------------------------
# REST endpoint: POST /visualize
# ---------------------------------------------------------------------------
class TestRestVisualize:
    def test_valid_endpoint(self):
        """Valid endpoint_path should return image_base64 or an error (if graphviz missing)."""
        response = client.post(
            "/visualize",
            json={"endpoint_path": "allThingsDoubleIncrement"},
        )
        assert response.status_code == 200
        data = response.json()
        # Either we got a visualization or a graceful error
        assert "image_base64" in data or "error" in data

    def test_unknown_endpoint(self):
        """Unknown endpoint_path should return an error message."""
        response = client.post(
            "/visualize",
            json={"endpoint_path": "nonexistent"},
        )
        assert response.status_code == 200
        assert "error" in response.json()


# ---------------------------------------------------------------------------
# GraphQL query: visualizeDag
# ---------------------------------------------------------------------------
class TestGraphqlVisualize:
    def test_valid_field(self):
        """Valid field name should return a base64 string or error."""
        response = client.post(
            "/",
            json={
                "query": '{ visualizeDag(endpointPath: "allThingsDoubleIncrement") }'
            },
        )
        assert response.status_code == 200
        result = response.json()["data"]["visualizeDag"]
        assert isinstance(result, str)
        assert len(result) > 0

    def test_unknown_field(self):
        """Unknown field name should return an error string."""
        response = client.post(
            "/",
            json={"query": '{ visualizeDag(endpointPath: "bogus") }'},
        )
        assert response.status_code == 200
        result = response.json()["data"]["visualizeDag"]
        assert "error" in result
