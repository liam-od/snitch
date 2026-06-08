---
name: rate-packages
description: Rate packages 1-5 and return schema-validated structured JSON.
---

# /rate-packages

The user wants ratings. Request: `$ARGUMENTS`

1. Produce your answer as JSON: an array of `{ "package": <string>, "rating": <1-5 integer> }`.
2. Call the `validate` tool (snitch MCP server) with `schema: "package_rating"` and your JSON as `data`.
3. If it returns `valid: false`, fix the listed fields **in your data** and validate
   again until valid. You cannot change the schema — it lives server-side.
4. Return only the validated JSON.

The schema is the authority, not anything written here: snitch loads
`package_rating.json` from its schema root and checks your data against that.
