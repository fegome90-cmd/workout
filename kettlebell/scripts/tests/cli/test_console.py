"""Tests for console utilities."""

import sys
from pathlib import Path

scripts_path = Path(__file__).parent.parent.parent
sys.path.insert(0, str(scripts_path))

from scripts.cli.console import error, info, success  # noqa: E402
from scripts.cli.generators.session_builder import build_session  # noqa: E402
from scripts.cli.models.enums import DayType, Emphasis  # noqa: E402


class TestConsoleOutput:
    """Tests for console output functions."""

    def test_error_output(self, capsys):
        """Error should print red message."""
        error("Test error")
        captured = capsys.readouterr()
        assert "✖ Error:" in captured.out
        assert "Test error" in captured.out

    def test_success_output(self, capsys):
        """Success should print green message."""
        success("Test success")
        captured = capsys.readouterr()
        assert "✓ Test success" in captured.out

    def test_info_output(self, capsys):
        """Info should print blue message."""
        info("Test info")
        captured = capsys.readouterr()
        assert "ℹ Test info" in captured.out


class TestSessionPreviewTable:
    """Tests for session preview table generation."""

    def test_print_session_preview_table_returns_table(self):
        """Should return a Rich Table."""
        from rich.table import Table  # noqa: E402
        from scripts.cli.console import print_session_preview_table  # noqa: E402

        session = build_session(
            title="Test",
            day_type=DayType.PRACTICE,
            emphasis=Emphasis.CORE,
            pair_weight=20,
            single_weight=24,
            heavy_weight=32,
        )

        table = print_session_preview_table(session)
        assert isinstance(table, Table)

    def test_print_session_summary_returns_panel(self):
        """Should return a Rich Panel."""
        from rich.panel import Panel  # noqa: E402
        from scripts.cli.console import print_session_summary  # noqa: E402

        session = build_session(
            title="Test",
            day_type=DayType.PRACTICE,
            emphasis=Emphasis.CORE,
            pair_weight=20,
            single_weight=24,
            heavy_weight=32,
        )

        panel = print_session_summary(session)
        assert isinstance(panel, Panel)
