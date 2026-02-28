# Strawberry GraphQL + Hamilton Subgraph Template

This template creates an [Apollo Federation] subgraph with
[Strawberry GraphQL] and [Apache Hamilton] for DAG-based business logic.

## Getting started

```shell
# Clone/scaffold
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

## What's included

- **Strawberry GraphQL** schema with queries, mutations, entities, and
  [Apollo Federation] support.
- **Apache Hamilton** DAG powering all resolvers — business logic lives in
  pure functions (`api/thing_dag.py`), not in resolver code.
- **DAG visualization** via both a GraphQL query (`visualizeDag`) and a
  REST endpoint (`POST /visualize`), returning base64-encoded PNG images.
- Example tests and GitHub Actions CI workflows.

## Architecture

```
api/
├── thing_dag.py   # Hamilton node functions (pure business logic)
└── schema.py      # Strawberry types + resolvers (call Hamilton driver)
main.py            # FastAPI app, GraphQL router, REST /visualize endpoint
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

### Adding new DAG nodes

1. Add a function to `api/thing_dag.py`.
2. Add a corresponding Strawberry field/mutation in `api/schema.py` that
   calls `_driver.execute(["your_node_name"], inputs={...})`.
3. (Optional) Add the mapping in `_VIZ_MAP` to enable visualization.

### DAG Visualization

**GraphQL** — query `visualizeDag(endpointPath: "allThingsDoubleIncrement")`
to get a base64 PNG string.

**REST** — `POST /visualize` with body `{"endpoint_path": "allThingsDoubleIncrement"}`
to get `{"image_base64": "..."}`.

> Requires `graphviz` system package. Core GraphQL works without it.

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
[rover]: https://www.apollographql.com/docs/rover/getting-started
