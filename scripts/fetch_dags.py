"""Fetch Hamilton DAG visualizations and save them as PNGs.

Usage:
    python scripts/fetch_dags.py [OUTPUT_DIR]

OUTPUT_DIR defaults to the current working directory.
"""
import base64
import sys
from pathlib import Path

# Resolve repo root relative to this script so CWD doesn't matter.
_REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_REPO_ROOT))

from api.schema import hamilton  # noqa: E402

dags = {
    "thing_by_id": {"id": "1"},
    "all_things": {},
    "all_things_incremented_again": {},
    "create_thing": {"name": "test", "val": 0},
}

output_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
output_dir.mkdir(parents=True, exist_ok=True)

for ep, inputs in dags.items():
    try:
        b64 = hamilton.visualize(ep, inputs=inputs)
        if b64.startswith("error:"):
            print(f"Skipping {ep}: {b64}")
            continue
        (output_dir / f"dag_{ep}.png").write_bytes(base64.b64decode(b64))
        print(f"Saved dag_{ep}.png")
    except Exception as e:
        print(f"Exception for {ep}: {e}")
