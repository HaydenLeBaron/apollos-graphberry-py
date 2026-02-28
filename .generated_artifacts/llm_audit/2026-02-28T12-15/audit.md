# Audit Report — 2026-02-28T12:15

> **Reproducibility Prompt**
>
> Run the server, execute all tests (`python -m pytest tests/ -v`), capture screenshots of the Swagger docs at `/docs` and the Apollo Explorer at `/`, and compile everything into a timestamped audit report at `./.generated_artifacts/llm_audit/<YYYY-MM-DDTHH-MM>/audit.md`. All attachments should be localized inside the audit folder.
>
> Include:
> - a table of every test with its file and pass/fail status
> - a table of REST endpoints from Swagger
> - a table of GraphQL query fields from Apollo, embedded screenshots
> - a summary table
> - screenshots for each Hamilton DAG
> - and finally: at the top of the audit, include a prompt that could be used to create another similar audit.

---

## Summary

| Metric                      | Value                |
| --------------------------- | -------------------- |
| **Timestamp**               | 2026-02-28T12:15 UTC |
| **Python**                  | 3.13.7               |
| **pytest**                  | 9.0.2                |
| **Total Tests**             | 32                   |
| **Tests Passed**            | 32                   |
| **Tests Failed**            | 0                    |
| **Pass Rate**               | 100%                 |
| **REST Endpoints**          | 3                    |
| **GraphQL Query Fields**    | 6 (incl. federation) |
| **GraphQL Mutation Fields** | 1                    |
| **Hamilton DAGs**           | 4                    |

---

## Test Results

All 32 tests passed in **1.99s**.

### `tests/api/test_dag.py` — Hamilton DAG unit tests

| #   | Test                                               | Status |
| --- | -------------------------------------------------- | ------ |
| 1   | `test_driver_builds`                               | ✅ PASS |
| 2   | `test_thing_by_id_found`                           | ✅ PASS |
| 3   | `test_thing_by_id_not_found`                       | ✅ PASS |
| 4   | `test_all_things`                                  | ✅ PASS |
| 5   | `test_create_thing`                                | ✅ PASS |
| 6   | `test_increment_thing`                             | ✅ PASS |
| 7   | `test_all_things_incremented`                      | ✅ PASS |
| 8   | `test_all_things_incremented_again`                | ✅ PASS |
| 9   | `test_driver_execute_all_things_incremented_again` | ✅ PASS |

### `tests/api/test_e2e.py` — End-to-end tests

| #   | Test                                                                           | Status |
| --- | ------------------------------------------------------------------------------ | ------ |
| 10  | `TestThingQueryEdgeCases::test_nonexistent_id_returns_null`                    | ✅ PASS |
| 11  | `TestThingQueryEdgeCases::test_query_with_variables`                           | ✅ PASS |
| 12  | `TestCreateThingMutationEdgeCases::test_default_val_is_zero`                   | ✅ PASS |
| 13  | `TestCreateThingMutationEdgeCases::test_mutation_with_variables`               | ✅ PASS |
| 14  | `TestCreateThingMutationEdgeCases::test_created_thing_visible_in_things_query` | ✅ PASS |
| 15  | `TestVisualizeDagAllEndpoints::test_input_free_endpoints_return_base64`        | ✅ PASS |
| 16  | `TestVisualizeDagAllEndpoints::test_input_required_endpoints_return_error`     | ✅ PASS |
| 17  | `TestFederationIntrospection::test_service_sdl`                                | ✅ PASS |
| 18  | `TestFederationIntrospection::test_entities_unknown_id_returns_fallback`       | ✅ PASS |
| 19  | `TestSchemaIntrospection::test_schema_has_query_and_mutation_types`            | ✅ PASS |
| 20  | `TestSchemaIntrospection::test_thing_type_fields`                              | ✅ PASS |
| 21  | `TestRestVisualizeEdgeCases::test_valid_endpoint_returns_image`                | ✅ PASS |
| 22  | `TestRestVisualizeEdgeCases::test_missing_body_returns_422`                    | ✅ PASS |
| 23  | `TestRestVisualizeEdgeCases::test_empty_endpoint_path_returns_error`           | ✅ PASS |

### `tests/api/test_query.py` — GraphQL query tests

| #   | Test                                    | Status |
| --- | --------------------------------------- | ------ |
| 24  | `test_query_thing`                      | ✅ PASS |
| 25  | `test_entities_thing`                   | ✅ PASS |
| 26  | `test_query_things`                     | ✅ PASS |
| 27  | `test_query_all_things_increment_again` | ✅ PASS |
| 28  | `test_mutation_create_thing`            | ✅ PASS |

### `tests/api/test_visualize.py` — DAG visualization tests

| #   | Test                                       | Status |
| --- | ------------------------------------------ | ------ |
| 29  | `TestRestVisualize::test_valid_endpoint`   | ✅ PASS |
| 30  | `TestRestVisualize::test_unknown_endpoint` | ✅ PASS |
| 31  | `TestGraphqlVisualize::test_valid_field`   | ✅ PASS |
| 32  | `TestGraphqlVisualize::test_unknown_field` | ✅ PASS |

---

## REST Endpoints (Swagger)

| Method | Path         | Description                                          |
| ------ | ------------ | ---------------------------------------------------- |
| `GET`  | `/`          | Handle Http Get (GraphQL)                            |
| `POST` | `/`          | Handle Http Post (GraphQL)                           |
| `POST` | `/visualize` | Visualize DAG — returns base64 PNG of a Hamilton DAG |

### Swagger UI Screenshot

![Swagger Docs](swagger_docs.png)

---

## GraphQL Schema (Apollo Explorer)

### Query Fields

| Field                                  | Return Type  | Description                                                         |
| -------------------------------------- | ------------ | ------------------------------------------------------------------- |
| `_entities(representations: [_Any!]!)` | `[_Entity]!` | Federation entity resolution                                        |
| `_service`                             | `_Service!`  | Federation service SDL                                              |
| `allThingsIncrementAgain`              | `[Thing!]!`  | Get all Things with val incremented twice (multi-node Hamilton DAG) |
| `thing(id: ID!)`                       | `Thing`      | Look up a single Thing by ID                                        |
| `things`                               | `[Thing!]!`  | Return all Things                                                   |
| `visualizeDag(endpointPath: String!)`  | `String!`    | Return base64 PNG of a Hamilton DAG                                 |

### Mutation Fields

| Field                                       | Return Type | Description        |
| ------------------------------------------- | ----------- | ------------------ |
| `createThing(name: String!, val: Int! = 0)` | `Thing!`    | Create a new Thing |

### Types

| Type    | Fields                                 |
| ------- | -------------------------------------- |
| `Thing` | `id: ID!`, `name: String`, `val: Int!` |

### Apollo Explorer Screenshot

![Apollo Explorer](apollo_explorer.png)

---

## Hamilton DAG Visualizations

### `thing_by_id`
Input: `id: str` → Output: `Optional[dict]`

![thing_by_id DAG](dag_thing_by_id.png)

### `all_things`
No input → Output: `list[dict]`

![all_things DAG](dag_all_things.png)

### `all_things_incremented_again`
Multi-node DAG: `all_things` → `all_things_incremented` → `all_things_incremented_again`

![all_things_incremented_again DAG](dag_all_things_incremented_again.png)

### `create_thing`
Input: `name: str`, `val: int` → Output: `dict`

![create_thing DAG](dag_create_thing.png)

---

*Generated by LLM audit workflow on 2026-02-28T12:15 UTC.*
