"""
api/schema.py — Strawberry GraphQL schema wired to Hamilton DAGs.

Resolvers delegate to ``HamiltonSchema.resolve()`` so that all business logic
lives in pure Hamilton node functions (api/thing_dag.py).
"""

from __future__ import annotations

from typing import Optional

import strawberry
from strawberry.schema_directive import Location

from api import thing_dag
from api.hamilton_strawberry import HamiltonSchema


# ---------------------------------------------------------------------------
# Hamilton integration (single instance, used by main.py too)
# ---------------------------------------------------------------------------
hamilton = HamiltonSchema(thing_dag)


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
        data = hamilton.resolve(thing_dag.thing_by_id, {"id": str(id_)})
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
        data = hamilton.resolve(thing_dag.thing_by_id, {"id": str(id)})
        if data is None:
            return None
        return _dict_to_thing(data)

    @strawberry.field
    def things(self) -> list[Thing]:
        """Return all Things (backed by Hamilton DAG)."""
        return [_dict_to_thing(d) for d in hamilton.resolve(thing_dag.all_things)]

    @strawberry.field
    def all_things_increment_again(self) -> list[Thing]:
        """Get all Things with val incremented twice (multi-node Hamilton DAG).

        Demonstrates DAG composition:
          all_things → all_things_incremented → all_things_incremented_again
        """
        return [
            _dict_to_thing(d)
            for d in hamilton.resolve(thing_dag.all_things_incremented_again)
        ]

    @strawberry.field
    def visualize_dag(self, endpoint_path: str) -> str:
        """Return a base64-encoded PNG of the Hamilton DAG for a given field.

        Pass the Hamilton DAG function name (e.g. "all_things_incremented_again").
        """
        return hamilton.visualize(endpoint_path)


# ---------------------------------------------------------------------------
# Mutations
# ---------------------------------------------------------------------------
@strawberry.type
class Mutation:
    @strawberry.mutation
    def create_thing(self, name: str, val: int = 0) -> Thing:
        """Create a new Thing (backed by Hamilton DAG)."""
        data = hamilton.resolve(thing_dag.create_thing, {"name": name, "val": val})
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
