#!/bin/bash
# -----------------------------------------------------------------------
# openapi_schema_generate.sh
#
# (Re)generates ./dumps/openapi.dump.json from main.app.
#
# This is a convenience dump so you can version-control and diff the
# OpenAPI schema that FastAPI produces.
# -----------------------------------------------------------------------

set -euo pipefail

REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DUMP_DIR="${REPO_ROOT}/api/.derived_artifacts"
DUMP_FILE="${DUMP_DIR}/openapi.dump.json"

# Activate virtualenv
source "${REPO_ROOT}/.virtualenv/bin/activate"

# Ensure dump directory exists
mkdir -p "${DUMP_DIR}"

python -c "
import json
from main import app
print(json.dumps(app.openapi(), indent=2))
" > "${DUMP_FILE}"

echo "✅  OpenAPI schema dumped to ${DUMP_FILE}"
