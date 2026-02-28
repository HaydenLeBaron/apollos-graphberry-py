"""
api/thing_dag.py — Hamilton DAG nodes for Thing domain logic.

Each function is a Hamilton node. Parameter names define DAG edges:
Hamilton automatically wires function outputs to downstream inputs
that share the same name (signature-based wiring).
"""

from __future__ import annotations

from typing import Optional


# ---------------------------------------------------------------------------
# In-memory store (replace with your real data source)
# ---------------------------------------------------------------------------
_THINGS: dict[str, dict] = {
    "1": {"id": "1", "name": "Thing", "val": 0},
    "2": {"id": "2", "name": "Widget", "val": 10},
    "3": {"id": "3", "name": "Gadget", "val": 20},
}


# ---------------------------------------------------------------------------
# Hamilton node functions
# ---------------------------------------------------------------------------

def thing_by_id(id: str) -> Optional[dict]:
    """Look up a single Thing by its ID."""
    return _THINGS.get(id)


def all_things() -> list[dict]:
    """Return every Thing in the store."""
    return list(_THINGS.values())


def create_thing(name: str, val: int = 0) -> dict:
    """Create a new Thing and persist it in the store."""
    new_id = str(max((int(k) for k in _THINGS), default=0) + 1)
    thing = {"id": new_id, "name": name, "val": val}
    _THINGS[new_id] = thing
    return thing


def increment_thing(thing: dict) -> dict:
    """Return a copy of *thing* with val incremented by 1."""
    return {**thing, "val": thing["val"] + 1}


def all_things_incremented(all_things: list[dict]) -> list[dict]:
    """Apply increment_thing once to every Thing."""
    return [increment_thing(t) for t in all_things]


def all_things_incremented_again(all_things_incremented: list[dict]) -> list[dict]:
    """Apply increment_thing a second time to every Thing.

    This is the multi-node DAG demonstration:
      all_things -> all_things_incremented -> all_things_incremented_again
    Each arrow is inferred by Hamilton from the function signatures.
    """
    return [increment_thing(t) for t in all_things_incremented]
