"""
E2E tests for GraphQL endpoints — covers edge cases, error handling,
GraphQL variables, federation introspection, schema introspection,
and REST /visualize validation that the existing test_query.py and
test_visualize.py do NOT exercise.

NOTE: test_query.py already covers happy-path E2E for:
  - thing(id: "1")  → correct fields
  - things           → list with seed data
  - allThingsIncrementAgain → DAG composition (+2)
  - createThing      → inline mutation
  - _entities        → known ID resolution
"""

from fastapi.testclient import TestClient

from main import app


client = TestClient(app)


# ---------------------------------------------------------------------------
# Query: thing(id: ID!) — edge cases
# ---------------------------------------------------------------------------
class TestThingQueryEdgeCases:
    def test_nonexistent_id_returns_null(self):
        """Querying a non-existent ID should return null, not an error."""
        response = client.post(
            "/", json={"query": '{ thing(id: "999") { id name val } }'}
        )
        assert response.status_code == 200
        data = response.json()
        assert "errors" not in data
        assert data["data"]["thing"] is None

    def test_query_with_variables(self):
        """Exercise the GraphQL variables path (not inline literals)."""
        query = """
            query GetThing($id: ID!) {
                thing(id: $id) { id name val }
            }
        """
        response = client.post(
            "/", json={"query": query, "variables": {"id": "2"}}
        )
        assert response.status_code == 200
        thing = response.json()["data"]["thing"]
        assert thing["id"] == "2"
        assert thing["name"] == "Widget"
        assert thing["val"] == 10


# ---------------------------------------------------------------------------
# Mutation: createThing — edge cases & round-trip
# ---------------------------------------------------------------------------
class TestCreateThingMutationEdgeCases:
    def test_default_val_is_zero(self):
        """Omitting val should default to 0."""
        query = """
            mutation { createThing(name: "DefaultVal") { id name val } }
        """
        response = client.post("/", json={"query": query})
        assert response.status_code == 200
        thing = response.json()["data"]["createThing"]
        assert thing["name"] == "DefaultVal"
        assert thing["val"] == 0
        assert thing["id"] is not None

    def test_mutation_with_variables(self):
        """Exercise the variables path for mutations."""
        query = """
            mutation CreateThing($name: String!, $val: Int!) {
                createThing(name: $name, val: $val) { id name val }
            }
        """
        response = client.post(
            "/",
            json={"query": query, "variables": {"name": "VarThing", "val": 77}},
        )
        assert response.status_code == 200
        thing = response.json()["data"]["createThing"]
        assert thing["name"] == "VarThing"
        assert thing["val"] == 77

    def test_created_thing_visible_in_things_query(self):
        """Round-trip: create a Thing, then verify it appears in the things list."""
        # Create
        create_resp = client.post(
            "/",
            json={
                "query": 'mutation { createThing(name: "RoundTrip", val: 42) { id name val } }'
            },
        )
        assert create_resp.status_code == 200
        created = create_resp.json()["data"]["createThing"]
        new_id = created["id"]

        # Read back
        things_resp = client.post(
            "/", json={"query": "{ things { id name val } }"}
        )
        assert things_resp.status_code == 200
        all_things = things_resp.json()["data"]["things"]
        match = [t for t in all_things if t["id"] == new_id]
        assert len(match) == 1
        assert match[0]["name"] == "RoundTrip"
        assert match[0]["val"] == 42


# ---------------------------------------------------------------------------
# Query: visualizeDag — parameterised over all valid endpoints
# ---------------------------------------------------------------------------
class TestVisualizeDagAllEndpoints:
    """Verify every key in _VIZ_MAP returns the expected response."""

    # Endpoints whose DAG nodes have no required inputs
    INPUT_FREE_ENDPOINTS = [
        "all_things",
        "all_things_incremented_again",
    ]

    # Endpoints whose DAG nodes require inputs (id, name, etc.)
    # Hamilton visualization will error because inputs aren't provided.
    INPUT_REQUIRED_ENDPOINTS = [
        "thing_by_id",
        "create_thing",
    ]

    def _viz_query(self, ep: str) -> dict:
        response = client.post(
            "/",
            json={
                "query": """
                    query Viz($ep: String!) {
                        visualizeDag(endpointPath: $ep)
                    }
                """,
                "variables": {"ep": ep},
            },
        )
        assert response.status_code == 200, f"HTTP failed for endpoint: {ep}"
        return response.json()

    def test_input_free_endpoints_return_base64(self):
        """Endpoints with no required inputs should return valid base64 PNG."""
        for ep in self.INPUT_FREE_ENDPOINTS:
            result = self._viz_query(ep)["data"]["visualizeDag"]
            assert isinstance(result, str) and len(result) > 0
            assert not result.startswith("error"), (
                f"Unexpected error for '{ep}': {result}"
            )

    def test_input_required_endpoints_return_error(self):
        """Endpoints requiring inputs should return an error string."""
        for ep in self.INPUT_REQUIRED_ENDPOINTS:
            result = self._viz_query(ep)["data"]["visualizeDag"]
            assert isinstance(result, str) and len(result) > 0
            assert result.startswith("error"), (
                f"Expected error for '{ep}' but got: {result[:80]}"
            )


# ---------------------------------------------------------------------------
# Federation introspection
# ---------------------------------------------------------------------------
class TestFederationIntrospection:
    def test_service_sdl(self):
        """_service { sdl } should return the federation SDL."""
        response = client.post(
            "/", json={"query": "{ _service { sdl } }"}
        )
        assert response.status_code == 200
        sdl = response.json()["data"]["_service"]["sdl"]
        assert isinstance(sdl, str)
        assert len(sdl) > 0
        # SDL should mention the Thing type
        assert "Thing" in sdl

    def test_entities_unknown_id_returns_fallback(self):
        """_entities with an unknown ID should return the fallback Thing (val=666)."""
        query = """
            query {
                _entities(representations: [{ __typename: "Thing", id: "unknown_999" }]) {
                    ...on Thing {
                        id
                        name
                        val
                    }
                }
            }
        """
        response = client.post("/", json={"query": query})
        assert response.status_code == 200
        entities = response.json()["data"]["_entities"]
        assert len(entities) == 1
        fallback = entities[0]
        assert fallback["id"] == "unknown_999"
        assert fallback["name"] == "Thing"
        assert fallback["val"] == 666


# ---------------------------------------------------------------------------
# Schema introspection
# ---------------------------------------------------------------------------
class TestSchemaIntrospection:
    def test_schema_has_query_and_mutation_types(self):
        """Standard __schema introspection should expose Query and Mutation."""
        query = """
            {
                __schema {
                    queryType { name }
                    mutationType { name }
                }
            }
        """
        response = client.post("/", json={"query": query})
        assert response.status_code == 200
        schema = response.json()["data"]["__schema"]
        assert schema["queryType"]["name"] == "Query"
        assert schema["mutationType"]["name"] == "Mutation"

    def test_thing_type_fields(self):
        """__type(name: "Thing") should list id, name, val fields."""
        query = """
            {
                __type(name: "Thing") {
                    name
                    fields {
                        name
                        type { kind ofType { name } }
                    }
                }
            }
        """
        response = client.post("/", json={"query": query})
        assert response.status_code == 200
        thing_type = response.json()["data"]["__type"]
        assert thing_type["name"] == "Thing"
        field_names = {f["name"] for f in thing_type["fields"]}
        assert {"id", "name", "val"}.issubset(field_names)


# ---------------------------------------------------------------------------
# REST POST /visualize — validation edge cases
# ---------------------------------------------------------------------------
class TestRestVisualizeEdgeCases:
    def test_valid_endpoint_returns_image(self):
        """Valid endpoint_path should return image_base64 (graphviz installed)."""
        response = client.post(
            "/visualize",
            json={"endpoint_path": "all_things"},
        )
        assert response.status_code == 200
        data = response.json()
        assert "image_base64" in data
        assert isinstance(data["image_base64"], str)
        assert len(data["image_base64"]) > 0

    def test_missing_body_returns_422(self):
        """POST /visualize with no JSON body should return 422."""
        response = client.post("/visualize")
        assert response.status_code == 422

    def test_empty_endpoint_path_returns_error(self):
        """An empty string endpoint_path should return an error."""
        response = client.post(
            "/visualize",
            json={"endpoint_path": ""},
        )
        assert response.status_code == 200
        assert "error" in response.json()
