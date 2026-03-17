"""
Test configuration: mock heavy UI deps (rich, typer) so that
tests exercising pure sqlite3 logic don't require them installed.
"""

import sys
from unittest.mock import MagicMock

# Mock UI libraries before any test module loads src.cli.
# Our tests only exercise the sqlite3 context manager and validation logic.
for mod in ("rich", "rich.console", "rich.table", "rich.panel", "typer"):
    sys.modules.setdefault(mod, MagicMock())
