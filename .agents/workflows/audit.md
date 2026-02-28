---
description: Perform a project audit
---

Run the server, execute all tests (`python -m pytest tests/ -v`), capture screenshots of the Swagger docs at `/docs` and the Apollo Explorer at `/`, and compile everything into a timestamped audit report at `./.generated_artifacts/llm_audit/<YYYY-MM-DDTHH-MM-I>/audit.md`. All atachem

Include:
- a table of every test with its file and pass/fail status
- a table of REST endpoints from Swagger
- a table of GraphQL query fields from Apollo, embedded screenshots
- a summary table
- screenshots for each hamilton DAG (categorize by header whether they are graphql queries, mutations, subscriptions, or not graphql endpoints at all)
- and finally: at the top of the audit, include a prompt that could be used to create another similar audit.



You may find ./scripts helpful in generating audits.