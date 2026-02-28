from fastapi.testclient import TestClient

from main import app


client = TestClient(app)


def test_query_thing():
    response = client.post("/", json={"query": "{ thing(id: 1) { id name val } }"})
    assert response.status_code == 200
    assert response.json() == {"data": {"thing": {"id": "1", "name": "Thing", "val": 0}}}


def test_entities_thing():
    query = """
        query {
            _entities(representations: [{ __typename: "Thing", id: "1" }]) {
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
    assert response.json() == {"data": {"_entities": [{"id": "1", "name": "Thing", "val": 0}]}}


def test_query_things():
    response = client.post("/", json={"query": "{ things { id name val } }"})
    assert response.status_code == 200
    data = response.json()["data"]["things"]
    assert isinstance(data, list)
    assert len(data) >= 3
    # Check that IDs 1, 2, 3 are present
    ids = {t["id"] for t in data}
    assert {"1", "2", "3"}.issubset(ids)


def test_query_all_things_increment_again():
    """The multi-node DAG query: val should be +2 from the base."""
    response = client.post(
        "/", json={"query": "{ allThingsIncrementAgain { id name val } }"}
    )
    assert response.status_code == 200
    data = response.json()["data"]["allThingsIncrementAgain"]
    assert isinstance(data, list)
    assert len(data) >= 3
    # Thing with id=1 has base val=0, so double-incremented should be 2
    thing_1 = next(t for t in data if t["id"] == "1")
    assert thing_1["val"] == 2
    # Thing with id=2 has base val=10, so double-incremented should be 12
    thing_2 = next(t for t in data if t["id"] == "2")
    assert thing_2["val"] == 12
    # Thing with id=3 has base val=20, so double-incremented should be 22
    thing_3 = next(t for t in data if t["id"] == "3")
    assert thing_3["val"] == 22


def test_mutation_create_thing():
    response = client.post(
        "/",
        json={
            "query": 'mutation { createThing(name: "Alice", val: 5) { id name val } }'
        },
    )
    assert response.status_code == 200
    data = response.json()["data"]["createThing"]
    assert data["name"] == "Alice"
    assert data["val"] == 5
    assert data["id"] is not None
