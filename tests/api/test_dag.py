"""Tests for Hamilton DAG node functions (api/thing_dag.py)."""

from hamilton import driver

from api import thing_dag


def test_driver_builds():
    """The Hamilton driver should build successfully from thing_dag."""
    dr = driver.Builder().with_modules(thing_dag).build()
    assert dr is not None


def test_thing_by_id_found():
    result = thing_dag.thing_by_id("1")
    assert result is not None
    assert result["id"] == "1"
    assert result["name"] == "Thing"
    assert result["val"] == 0


def test_thing_by_id_not_found():
    result = thing_dag.thing_by_id("999")
    assert result is None


def test_all_things():
    result = thing_dag.all_things()
    assert isinstance(result, list)
    assert len(result) >= 3


def test_create_thing():
    result = thing_dag.create_thing("TestItem", val=42)
    assert result["name"] == "TestItem"
    assert result["val"] == 42
    assert result["id"] is not None


def test_increment_thing():
    thing = {"id": "1", "name": "Test", "val": 5}
    result = thing_dag.increment_thing(thing)
    assert result["val"] == 6
    # Original should be unchanged
    assert thing["val"] == 5


def test_all_things_incremented():
    things = [
        {"id": "1", "name": "A", "val": 0},
        {"id": "2", "name": "B", "val": 10},
    ]
    result = thing_dag.all_things_incremented(things)
    assert result[0]["val"] == 1
    assert result[1]["val"] == 11


def test_all_things_incremented_again():
    incremented = [
        {"id": "1", "name": "A", "val": 1},
        {"id": "2", "name": "B", "val": 11},
    ]
    result = thing_dag.all_things_incremented_again(incremented)
    assert result[0]["val"] == 2
    assert result[1]["val"] == 12


def test_driver_execute_all_things_incremented_again():
    """Full DAG execution: all_things → incremented → double_incremented."""
    dr = driver.Builder().with_modules(thing_dag).build()
    result = dr.execute(["all_things_incremented_again"])
    data = result["all_things_incremented_again"]
    assert isinstance(data, list)
    # Thing id=1 has val=0, double-incremented → 2
    t1 = next(t for t in data if t["id"] == "1")
    assert t1["val"] == 2
