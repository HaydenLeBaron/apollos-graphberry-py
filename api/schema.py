"""
api/schema.py — Strawberry GraphQL schema wired to Hamilton DAGs.

Resolvers delegate to hamilton.driver.execute() so that all business logic
lives in pure Hamilton node functions (api/thing_dag.py).

The `hamilton_resolve` helper eliminates boilerplate: pass a DAG function
reference and inputs, get back the executed result — no magic strings.
"""

from __future__ import annotations

import base64
from typing import Any, Callable, Optional

import strawberry
from hamilton import driver
from strawberry.schema_directive import Location

from api import thing_dag


# ---------------------------------------------------------------------------
# Hamilton Driver (built once at import time)
# ---------------------------------------------------------------------------
_driver = driver.Builder().with_modules(thing_dag).build()


def hamilton_resolve(dag_func: Callable, inputs: dict[str, Any] | None = None) -> Any:
    """Execute a single Hamilton node by function reference and return its result.

    Eliminates repeated driver.execute / dict-lookup boilerplate.
    """
    result = _driver.execute([dag_func.__name__], inputs=inputs or {})
    return result[dag_func.__name__]


# Visualization map: DAG function → its Hamilton final vars.
# Keyed by function reference so callers never need raw strings.
_VIZ_FUNCS: list[Callable] = [
    thing_dag.thing_by_id,
    thing_dag.all_things,
    thing_dag.all_things_incremented_again,
    thing_dag.create_thing,
]
_VIZ_MAP: dict[str, list[str]] = {
    fn.__name__: [fn.__name__] for fn in _VIZ_FUNCS
}

# FIXME: this is unsafe.
def _dict_to_thing(d: dict) -> "Thing":
    """Convert a raw dict from the DAG into a Strawberry Thing."""
    return Thing(id=strawberry.ID(d["id"]), name=d["name"], val=d["val"])


# ---------------------------------------------------------------------------
# Schema directives
# ---------------------------------------------------------------------------
@strawberry.schema_directive(locations=[Location.SCHEMA])
class Contact:
    name: str = strawberry.field(description="Contact title of the subgraph owner")
    url: Optional[str] = strawberry.field(
        description="URL where the subgraph's owner can be reached"
    )
    description: Optional[str] = strawberry.field(
        description="Other relevant notes can be included here; supports markdown links"
    )


# ---------------------------------------------------------------------------
# Types
# ---------------------------------------------------------------------------
@strawberry.federation.type(keys=["id"])
class Thing:
    id: strawberry.ID
    name: Optional[str]
    val: int

    @classmethod
    def resolve_reference(cls, **representation) -> "Thing":
        id_ = strawberry.ID(representation["id"])
        data = hamilton_resolve(thing_dag.thing_by_id, {"id": str(id_)})
        if data is None:
            return cls(id=id_, name="Thing", val=666)
        return _dict_to_thing(data)


# ---------------------------------------------------------------------------
# Queries
# ---------------------------------------------------------------------------
@strawberry.type
class Query:
    @strawberry.field
    def thing(self, id: strawberry.ID) -> Optional[Thing]:
        """Look up a single Thing by ID (backed by Hamilton DAG)."""
        data = hamilton_resolve(thing_dag.thing_by_id, {"id": str(id)})
        if data is None:
            return None
        return _dict_to_thing(data)

    @strawberry.field
    def things(self) -> list[Thing]:
        """Return all Things (backed by Hamilton DAG)."""
        return [_dict_to_thing(d) for d in hamilton_resolve(thing_dag.all_things)]

    @strawberry.field
    def all_things_increment_again(self) -> list[Thing]:
        """Get all Things with val incremented twice (multi-node Hamilton DAG).

        Demonstrates DAG composition:
          all_things → all_things_incremented → all_things_incremented_again
        """
        return [
            _dict_to_thing(d)
            for d in hamilton_resolve(thing_dag.all_things_incremented_again)
        ]

    @strawberry.field
    def visualize_dag(self, endpoint_path: str) -> str:
        """Return a base64-encoded PNG of the Hamilton DAG for a given field.

        Pass the Hamilton DAG function name (e.g. "all_things_incremented_again").
        """
        final_vars = _VIZ_MAP.get(endpoint_path)
        if not final_vars:
            return f"error: unknown endpoint '{endpoint_path}'"
        try:
            viz = _driver.visualize_execution(
                final_vars,
                inputs={},
                render_kwargs={"view": False},
            )
            return base64.b64encode(viz.pipe(format="png")).decode("utf-8")
        except Exception as e:
            return f"error: {e}"


# ---------------------------------------------------------------------------
# Mutations
# ---------------------------------------------------------------------------
@strawberry.type
class Mutation:
    @strawberry.mutation
    def create_thing(self, name: str, val: int = 0) -> Thing:
        """Create a new Thing (backed by Hamilton DAG)."""
        data = hamilton_resolve(thing_dag.create_thing, {"name": name, "val": val})
        return _dict_to_thing(data)


# ---------------------------------------------------------------------------
# Schema
# ---------------------------------------------------------------------------
schema = strawberry.federation.Schema(
    Query,
    Mutation,
    schema_directives=[
        Contact(
            name="Server Team",
            url="https://myteam.slack.com/archives/teams-chat-room-url",
            description=(
                "send urgent issues to [#oncall]"
                "(https://yourteam.slack.com/archives/oncall)."
            ),
        )
    ],
)
