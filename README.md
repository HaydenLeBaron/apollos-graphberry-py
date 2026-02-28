# Strawberry GraphQL + Hamilton Subgraph Template

An extended [Apollo Federation] subgraph built with
[Strawberry GraphQL], [FastAPI], and [Apache Hamilton].

> **Forked from**
> [`strawberry-graphql/subgraph-template-strawberry-fastapi`](https://github.com/strawberry-graphql/subgraph-template-strawberry-fastapi)
> (commit [`f490c35`](https://github.com/strawberry-graphql/subgraph-template-strawberry-fastapi/commit/f490c3568eb260a3aba3b8107fbbff639768a3bd)).
> See [Changes from the original template](#changes-from-the-original-template) below for a full diff summary.

---

## Getting started

```shell
# Clone / scaffold
rover template use -t subgraph-python-strawberry-fastapi

# Set up Python environment
python -m venv .virtualenv
source .virtualenv/bin/activate
pip install -r requirements.txt -r requirements-dev.txt

# (Optional) Install graphviz for DAG visualization
brew install graphviz  # macOS
```

### Running the server

```bash
uvicorn main:app --reload
```

Visit [http://localhost:8000](http://localhost:8000) for the Apollo Sandbox GraphQL IDE.

### Running tests

```bash
python -m pytest tests/ -v
```

---

## What's included

- **Strawberry GraphQL** schema with queries, mutations, entities, and
  [Apollo Federation] support.
- **Apache Hamilton** DAG powering all resolvers — business logic lives in
  pure functions (`api/thing_dag.py`), not in resolver code.
- **`HamiltonSchema` helper** (`api/hamilton_strawberry.py`) — a reusable
  wrapper that eliminates boilerplate when wiring Hamilton to Strawberry.
- **DAG visualization** via both a GraphQL query (`visualizeDag`) and a
  REST endpoint (`POST /visualize`), returning base64-encoded PNG images.
- **Utility scripts** (`scripts/`) for running the server, tests, fetching
  DAG images, and generating schema dumps (GraphQL & OpenAPI).
- **Derived schema artifacts** (`api/.derived_artifacts/`) — committed
  GraphQL and OpenAPI schema dumps for diffing and review.
- Comprehensive **test suites** covering DAG logic, GraphQL queries,
  visualization, and full end-to-end scenarios.
- An **audit workflow** (`.agents/workflows/audit.md`) for automated project
  health checks.
- GitHub Actions CI workflows.

---

## Architecture

```
api/
├── hamilton_strawberry.py          # HamiltonSchema — Hamilton ↔ Strawberry glue
├── thing_dag.py                    # Hamilton node functions (pure business logic)
├── schema.py                       # Strawberry types + resolvers (call Hamilton driver)
└── .derived_artifacts/
    ├── graphql_schema.dump.graphql # Committed GraphQL schema snapshot
    └── openapi.dump.json           # Committed OpenAPI schema snapshot
main.py                             # FastAPI app, GraphQL router, REST /visualize endpoint
scripts/                            # Dev scripts (server, tests, schema generation, DAG fetch)
tests/api/                          # test_dag, test_query, test_visualize, test_e2e
```

### Hamilton DAG

[Apache Hamilton](https://hamilton.dagworks.io/) lets you express
computation as a directed acyclic graph of pure Python functions.
Each function's **parameter names** define its upstream dependencies —
Hamilton wires them automatically.

**Example multi-node DAG** (`allThingsDoubleIncrement`):

```
all_things → all_things_incremented → all_things_incremented_again
```

### `HamiltonSchema` helper

`api/hamilton_strawberry.py` provides `HamiltonSchema`, a thin wrapper around
the Hamilton `Driver` that:

- Auto-discovers all public functions in the DAG modules and registers them
  for visualization.
- Exposes `resolve(dag_func, inputs)` — execute a single node by function
  reference and return the result directly.
- Exposes `visualize(endpoint_path)` and `visualize_for_func(dag_func)` —
  return base64-encoded PNG DAG diagrams.

### Adding new DAG nodes

1. Add a function to `api/thing_dag.py`.
2. Add a corresponding Strawberry field/mutation in `api/schema.py` that
   calls `hamilton.resolve(thing_dag.your_node, inputs={...})`.
3. Visualization is auto-registered — no manual mapping needed.

### DAG Visualization

**GraphQL** — query `visualizeDag(endpointPath: "all_things_incremented_again")`
to get a base64 PNG string.

**REST** — `POST /visualize` with body `{"endpoint_path": "all_things_incremented_again"}`
to get `{"image_base64": "..."}`.

> Requires `graphviz` system package. Core GraphQL works without it.

---

## Scripts

| Script                               | Purpose                                              |
| ------------------------------------ | ---------------------------------------------------- |
| `scripts/run_server.sh`              | Start the uvicorn dev server                         |
| `scripts/test.sh`                    | Run the test suite                                   |
| `scripts/graphql_schema_generate.sh` | Dump the GraphQL schema to `api/.derived_artifacts/` |
| `scripts/openapi_schema_generate.sh` | Dump the OpenAPI schema to `api/.derived_artifacts/` |
| `scripts/fetch_dags.sh`              | Fetch DAG visualization PNGs from a running server   |
| `scripts/fetch_dags.py`              | Python helper for DAG fetching                       |
| `scripts/open_swagger.sh`            | Open the Swagger UI (`/docs`) in a browser           |
| `scripts/open_apollo.sh`             | Open the Apollo Sandbox (`/`) in a browser           |

---

## Changes from the original template

This repository extends the upstream
[`subgraph-template-strawberry-fastapi`](https://github.com/strawberry-graphql/subgraph-template-strawberry-fastapi)
template (commit `f490c35`) with the following changes:

### Added

| What                            | Files                                                               | Description                                                                                                                                                                                |
| ------------------------------- | ------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **Apache Hamilton integration** | `requirements.txt`                                                  | Added `sf-hamilton[visualization]>=1.60.0` dependency.                                                                                                                                     |
| **DAG node functions**          | `api/thing_dag.py` *(new)*                                          | Pure-function business logic: `thing_by_id`, `all_things`, `create_thing`, `increment_thing`, `all_things_incremented`, `all_things_incremented_again`. In-memory data store.              |
| **`HamiltonSchema` helper**     | `api/hamilton_strawberry.py` *(new)*                                | Reusable `HamiltonSchema` class that wraps the Hamilton driver, auto-registers DAG functions for visualization, and provides `resolve()` / `visualize()` / `visualize_for_func()` methods. |
| **REST visualization endpoint** | `main.py`                                                           | `POST /visualize` returns base64-encoded DAG PNGs. Also injects DAG images into FastAPI route descriptions for Swagger UI.                                                                 |
| **Schema dump artifacts**       | `api/.derived_artifacts/` *(new)*                                   | Committed GraphQL (`.graphql`) and OpenAPI (`.json`) schema snapshots.                                                                                                                     |
| **Utility scripts**             | `scripts/` *(new dir, 8 files)*                                     | Server, test, schema generation, DAG fetching, and browser-open helpers.                                                                                                                   |
| **Expanded test suites**        | `tests/api/test_dag.py`, `test_e2e.py`, `test_visualize.py` *(new)* | DAG unit tests, full end-to-end GraphQL tests, and visualization tests.                                                                                                                    |
| **Audit workflow**              | `.agents/workflows/audit.md` *(new)*                                | Automated audit workflow: run tests, capture screenshots, generate timestamped reports.                                                                                                    |
| **Audit reports**               | `.generated_artifacts/llm_audit/` *(new)*                           | Timestamped audit reports with screenshots and test results.                                                                                                                               |

### Modified

| What                          | Description                                                                                                                                                                                                                                                                          |
| ----------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **`api/schema.py`**           | Resolvers now delegate to `HamiltonSchema.resolve()` instead of returning hardcoded values. Added `val` field to `Thing`, a `things` query, `allThingsIncrementAgain` query, and `visualizeDag` query. Mutation changed from `createUser` (stub) to `createThing` (Hamilton-backed). |
| **`main.py`**                 | Added FastAPI metadata (title, description, version). Added `POST /visualize` REST endpoint and DAG image injection into Swagger docs.                                                                                                                                               |
| **`tests/api/test_query.py`** | Expanded from 1 basic query test to cover `thing`, `things`, `allThingsIncrementAgain`, `createThing`, and federation `_entities` queries.                                                                                                                                           |
| **`requirements.txt`**        | Added `sf-hamilton[visualization]>=1.60.0`.                                                                                                                                                                                                                                          |

---

## Apollo Studio Configuration

Add these repository secrets to enable schema checks/publishing:

- `APOLLO_KEY` — Apollo Studio API key
- `APOLLO_GRAPH_REF` — `graph-name@variant-name`
- `PRODUCTION_URL` — deployed subgraph URL
- `SUBGRAPH_NAME` — subgraph name in Apollo Studio

## Subgraph security

Set the `ROUTER_SECRET` environment variable and send the
`Router-Authorization` header from your router to restrict public access.

[apollo federation]: https://www.apollographql.com/docs/federation/
[strawberry graphql]: https://strawberry.rocks/
[apache hamilton]: https://hamilton.dagworks.io/
[FastAPI]: https://fastapi.tiangolo.com/
[rover]: https://www.apollographql.com/docs/rover/getting-started
