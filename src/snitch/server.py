"""Entry point: register the validate tool and run the server over stdio."""

from __future__ import annotations

from snitch.app import mcp
from snitch import validate as _validate  # noqa: F401  registers via decorator side effect


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
