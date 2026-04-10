"""Entry point for python -m execution."""

import os
import sys

from scripts.cli.main import app


def _resolve_prog_name() -> str:
    """Detect how the CLI was invoked for clean help output."""
    # If invoked via wrapper script, argv[0] contains the wrapper name
    if sys.argv and sys.argv[0]:
        basename = os.path.basename(sys.argv[0])
        if basename and basename != "__main__.py" and not basename.startswith("-"):
            return basename
    return "kettlebell"


if __name__ == "__main__":
    app(prog_name=_resolve_prog_name())
