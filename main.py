"""
main.py — FastAPI application with Strawberry GraphQL and Hamilton DAG visualization.
"""

from http import HTTPStatus
from os import environ
from typing import Awaitable, Callable

import base64

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from strawberry.fastapi import GraphQLRouter

from api.schema import schema, _driver, _VIZ_MAP


app = FastAPI(
    title="Strawberry + Hamilton Subgraph",
    description="Apollo Federation subgraph powered by Strawberry GraphQL and Apache Hamilton.",
    version="0.1.0",
)

origins = [
    "https://studio.apollographql.com",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

graphql_app = GraphQLRouter[None, None](schema, path="/", graphql_ide="apollo-sandbox")

app.include_router(graphql_app)


# ---------------------------------------------------------------------------
# Router security middleware
# ---------------------------------------------------------------------------
@app.middleware("http")
async def check_router_security(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    router_secret = environ.get("ROUTER_SECRET")
    if router_secret is None:
        return await call_next(request)
    if request.headers.get("Router-Authorization") != router_secret:
        return Response(status_code=HTTPStatus.UNAUTHORIZED)
    return await call_next(request)


# ---------------------------------------------------------------------------
# REST DAG visualization endpoint (mirrors the reference pattern)
# ---------------------------------------------------------------------------
class VisualizeRequest(BaseModel):
    endpoint_path: str = Field(description="The GraphQL field name to visualize")
    inputs: dict = Field(default_factory=dict)


@app.post("/visualize")
def visualize_dag(req: VisualizeRequest) -> dict:
    """Return a base64-encoded PNG of the Hamilton DAG for a given field."""
    final_vars = _VIZ_MAP.get(req.endpoint_path)
    if not final_vars:
        return {"error": f"Unknown endpoint: {req.endpoint_path}"}
    try:
        viz = _driver.visualize_execution(
            final_vars,
            inputs=req.inputs if req.inputs else {},
            render_kwargs={"view": False},
        )
        b64 = base64.b64encode(viz.pipe(format="png")).decode("utf-8")
        return {"image_base64": b64}
    except Exception as e:
        return {"error": str(e)}


from api import thing_dag as _dag

_ENDPOINT_DAGS = [
    {
        "path": "/",
        "dag_func": _dag.all_things_incremented_again,
        "inputs": {},
    },
]

for _spec in _ENDPOINT_DAGS:
    try:
        _final_vars = [_spec["dag_func"].__name__]
        _viz = _driver.visualize_execution(
            _final_vars,
            inputs=_spec["inputs"],
            render_kwargs={"view": False},
        )
        _b64 = base64.b64encode(_viz.pipe(format="png")).decode("utf-8")
        for _route in app.routes:
            if getattr(_route, "path", None) == _spec["path"]:
                _label = _spec["dag_func"].__name__
                _route.description = (getattr(_route, "description", "") or "") + (
                    f'\n\n**Hamilton DAG — {_label}**\n\n'
                    f'<img src="data:image/png;base64,{_b64}"/>'
                )
                break
    except Exception:
        pass  # Graceful degradation if graphviz is not installed

