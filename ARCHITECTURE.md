# Project Architecture

This document provides a high-level overview of the architecture of the **Strawberry GraphQL + Hamilton Subgraph Template**. The application is structured as an [Apollo Federation](https://www.apollographql.com/docs/federation/) subgraph powered by [FastAPI](https://fastapi.tiangolo.com/), [Strawberry GraphQL](https://strawberry.rocks/), and [Apache Hamilton](https://hamilton.dagworks.io/).

---

## High-Level Architecture

The core philosophy of this project is a strict separation of concerns, separating the API/transport layer (FastAPI + Strawberry) from the business logic layer (Apache Hamilton).

```mermaid
graph TD
    Client[Client / Apollo Gateway] -->|GraphQL / HTTP| FastAPI[FastAPI App]
    FastAPI -->|/graphql| Strawberry[Strawberry Router]
    FastAPI -->|/visualize| REST[REST Endpoint]
    
    Strawberry -->|Resolvers| HamiltonSchema[HamiltonSchema Wrapper]
    REST -->|POST| HamiltonSchema
    
    HamiltonSchema -->|Execute DAG| HamiltonDriver[Hamilton Driver]
    HamiltonDriver -->|Call pure functions| ThingDAG[thing_dag.py]
```

---

## Directory Structure

```text
.
├── api/
│   ├── hamilton_strawberry.py # HamiltonSchema wrapper (Hamilton ↔ Strawberry glue)
│   ├── thing_dag.py           # Pure-function business logic (Hamilton nodes)
│   ├── schema.py              # Strawberry schema types and resolvers
│   └── .derived_artifacts/    # Schema dumps for diffing and review
├── scripts/                   # Utility scripts for local dev and CI
├── tests/                     # Test suites (API, E2E, Hamilton DAG logic)
└── main.py                    # Application entrypoint (FastAPI setup)
```

---

## Key Components

### 1. API Entrypoint (`main.py`)
Provides the runtime environment.
- Sets up the **FastAPI** application.
- Mounts the `GraphQLRouter` provided by Strawberry onto the `/` or `/graphql` path, acting as the main interface for Apollo Federation.
- Includes a REST endpoint `POST /visualize` used to retrieve a base64-encoded PNG image of the Hamilton DAGs for debugging, documentation, or visualization.

### 2. GraphQL Schema Layer (`api/schema.py`)
Defines the GraphQL API interface.
- Built via **Strawberry**, integrating Apollo Federation directives (e.g., `@strawberry.federation.type`).
- Defines `Query` and `Mutation` structures.
- **No business logic exists here**. The actual execution is delegated entirely to Hamilton via `hamilton.resolve()`. This prevents "fat resolvers" and keeps the API surface strictly declaratory.

### 3. Execution Glue (`api/hamilton_strawberry.py`)
Serves as the bridge between Strawberry resolvers and Hamilton.
- Exposes `HamiltonSchema`, a thin, reusable wrapper around the Hamilton `Driver`.
- Auto-discovers public functions in the DAG modules.
- Takes inputs passed from Strawberry resolvers, triggers the target node inside Hamilton with `resolve()`, and returns the extracted outputs.

### 4. Business Logic Layer (`api/thing_dag.py`)
Defines the actual logic as a Directed Acyclic Graph (DAG) using **Apache Hamilton**.
- Operations are written as pure, decoupled Python functions.
- Function parameters implicitly define upstream dependencies, allowing Hamilton to auto-wire the complex execution graph.
- This layer makes unit testing easy, as you only need to assert the logic of individual Python functions without worrying about GraphQL context or server state.

---

## Workflow: From Request to Result

1. **Request Received**: The client or gateway queries a field (e.g., `thing(id: "1")`).
2. **Resolver Called**: The Strawberry resolver function handles the request in `api/schema.py`. It packages the arguments into a dictionary.
3. **Delegation**: The resolver calls `hamilton.resolve(thing_dag.thing_by_id, {"id": "1"})`.
4. **Graph Execution**: Hamilton analyzes the requested target node (`thing_by_id`), executes any required antecedent functions to assemble inputs, and calls the node logic.
5. **Response Translation**: The pure output from the DAG node is returned to the resolver, cast into the Strawberry `Thing` type, and sent back as a GraphQL response.

## Extensibility

To extend this subgraph:
1. Write pure functions containing your new logic in `api/thing_dag.py` (or a similar module).
2. Wire those functions to new graph types, queries, or mutations in `api/schema.py` via `hamilton.resolve(...)`.
3. The DAG is inherently self-documenting, and visualization updates automatically. You can retrieve new maps via the GraphQL `visualizeDag` query or the REST `/visualize` endpoint.
