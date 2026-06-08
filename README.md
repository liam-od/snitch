# snitch

Schema validation for model-generated data. Point it at a schema directory. The model generates
data, snitch checks it against a named schema and returns field-level errors. Use it anywhere
you need a checkpoint, before a tool call, before a write, or mid-skill.

## Add to a project

Drop a `.mcp.json` in your project root (copy from `.mcp.json.example`) and set
`SNITCH_SCHEMA_ROOT` to that project's schema directory:

```json
{
  "mcpServers": {
    "snitch": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/liam-od/snitch", "snitch"],
      "env": { "SNITCH_SCHEMA_ROOT": "/abs/path/to/YOUR_PROJECT/schemas" }
    }
  }
}
```

`uvx` fetches and runs snitch directly from GitHub. No install step. Restart your agent and
the `validate` tool is available.

## Schemas

A schema is a JSON Schema (Draft 2020-12) file in your schema root, named `<name>.json`.
See [`examples/schemas/package_rating.json`](examples/schemas/package_rating.json):

```json
{
  "type": "array",
  "items": {
    "type": "object",
    "additionalProperties": false,
    "required": ["package", "rating"],
    "properties": {
      "package": { "type": "string" },
      "rating": { "type": "integer", "minimum": 1, "maximum": 5 }
    }
  }
}
```

Schemas are loaded by name: `validate(schema="package_rating", data=…)`. The agent names a
schema but cannot supply or alter it. On a validation failure the only option is to fix the data.

## Using it from a skill

In a skill file, tell the agent to generate, validate, and retry:

```markdown
1. Produce your answer as JSON.
2. Call `validate` with `schema: "package_rating"` and your JSON as `data`.
3. If `valid: false`, fix the listed fields and validate again.
4. Return only the validated JSON.
```

See [`examples/skills/rate-packages/SKILL.md`](examples/skills/rate-packages/SKILL.md) for a
complete example.

A new validated output type requires one schema file and a skill that names it. No code changes.
