"""The generic core: validate model-generated data against a named JSON Schema.

This is the project-agnostic heart of snitch. It does NOT call a model and is
not specific to any project. The schema is referenced by *name* and loaded from
`SNITCH_SCHEMA_ROOT` (set per-project in that project's .mcp.json) — the caller
can name a schema but can never supply or alter the schema its data is checked
against. That source-of-truth boundary is the whole point: on a validation
failure the model's only lever is fixing its data, never moving the goalposts.

Note on enforcement: validating model *output* is inherently advisory — nothing
forces the model to route its answer through this tool. The skill instruction
drives that, and it's reliable, not guaranteed. The hard guarantee only comes
when this output feeds a tool whose *input* is validated (advise -> enforce).
"""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator
from pydantic import BaseModel

from snitch.app import mcp

# Per-project knob. Override in each project's .mcp.json via env. Falls back to
# the bundled example schemas so the server runs out of the box.
SCHEMA_ROOT = Path(
    os.environ.get("SNITCH_SCHEMA_ROOT", Path(__file__).parent.parent.parent / "examples" / "schemas")
).resolve()


class Outcome(BaseModel):
    valid: bool
    errors: list[str] = []


def _load(name: str) -> dict[str, Any]:
    """Load `<SCHEMA_ROOT>/<name>.json`, refusing anything that escapes the root.

    `name` comes from the model, so the containment check is load-bearing — it
    stops `../../etc/passwd` and any other traversal out of the trusted dir.
    """
    path = (SCHEMA_ROOT / f"{name}.json").resolve()
    if not path.is_relative_to(SCHEMA_ROOT):
        raise ValueError(f"schema name escapes root: {name!r}")
    if not path.is_file():
        raise ValueError(f"unknown schema {name!r} (looked in {SCHEMA_ROOT})")
    return json.loads(path.read_text())


@mcp.tool()
def validate(schema: str, data: Any) -> Outcome:
    """Validate `data` against a named JSON Schema; return field-level errors.

    `schema` is a NAME (e.g. "package_rating"), not a schema body — snitch loads
    the authoritative definition from SNITCH_SCHEMA_ROOT. Deterministic; no model
    call. Generate your data, call this, and on `valid: false` fix the listed
    fields in your DATA and call again until valid.
    """
    spec = _load(schema)
    errs = sorted(Draft202012Validator(spec).iter_errors(data), key=lambda e: list(e.path))
    if errs:
        return Outcome(
            valid=False,
            errors=[f"{'/'.join(map(str, e.path)) or '(root)'}: {e.message}" for e in errs],
        )
    return Outcome(valid=True)
