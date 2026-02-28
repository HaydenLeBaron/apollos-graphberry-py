"""
api/hamilton_strawberry.py — Hamilton ↔ Strawberry integration helper.

Provides `HamiltonSchema`, a thin wrapper around the Hamilton driver that
eliminates boilerplate in Strawberry schema files.  Usage::

    from api.hamilton_strawberry import HamiltonSchema
    from api import thing_dag

    hamilton = HamiltonSchema(thing_dag)

    # In a resolver:
    data = hamilton.resolve(thing_dag.thing_by_id, {"id": "1"})
"""

from __future__ import annotations

import base64
import inspect
from types import ModuleType
from typing import Any, Callable

from hamilton import driver


class HamiltonSchema:
    """Encapsulates a Hamilton driver and its visualization metadata.

    Parameters
    ----------
    *dag_modules : ModuleType
        One or more Python modules containing Hamilton node functions.
        Every public function in these modules is registered for DAG
        visualization.
    """

    def __init__(self, *dag_modules: ModuleType) -> None:
        self._driver = driver.Builder().with_modules(*dag_modules).build()

        # Auto-populate viz_map from all public functions in the DAG modules.
        self.viz_map: dict[str, list[str]] = {}
        for mod in dag_modules:
            for name, _ in inspect.getmembers(mod, inspect.isfunction):
                if not name.startswith("_"):
                    self.viz_map[name] = [name]

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def resolve(self, dag_func: Callable, inputs: dict[str, Any] | None = None) -> Any:
        """Execute a single Hamilton node by function reference.

        Returns the computed value directly (not wrapped in a dict).
        """
        result = self._driver.execute([dag_func.__name__], inputs=inputs or {})
        return result[dag_func.__name__]

    def visualize(self, endpoint_path: str, inputs: dict[str, Any] | None = None) -> str:
        """Return a base64-encoded PNG of the Hamilton DAG for *endpoint_path*.

        Returns an ``"error: ..."`` string on failure (missing graphviz, bad
        endpoint name, etc.) so callers never need try/except.
        """
        final_vars = self.viz_map.get(endpoint_path)
        if not final_vars:
            return f"error: unknown endpoint '{endpoint_path}'"
        try:
            viz = self._driver.visualize_execution(
                final_vars,
                inputs=inputs or {},
                render_kwargs={"view": False},
            )
            return base64.b64encode(viz.pipe(format="png")).decode("utf-8")
        except Exception as e:
            return f"error: {e}"

    def visualize_for_func(
        self, dag_func: Callable, inputs: dict[str, Any] | None = None
    ) -> str:
        """Return a base64-encoded PNG for a Hamilton node function reference.

        Convenience wrapper around :meth:`visualize` that accepts a function
        object instead of a string name.
        """
        return self.visualize(dag_func.__name__, inputs=inputs)
