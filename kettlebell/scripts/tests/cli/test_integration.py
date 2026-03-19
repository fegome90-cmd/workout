"""Integration tests for CLI commands."""

import sys
from pathlib import Path

scripts_path = Path(__file__).parent.parent.parent
sys.path.insert(0, str(scripts_path))

from scripts.cli.main import app  # noqa: E402
from typer.testing import CliRunner  # noqa: E402

runner = CliRunner()


class TestSessionCreateFlow:
    """End-to-end tests for session creation."""

    def test_create_session_simple(self, tmp_path):
        """Create basic session without vault."""
        output = tmp_path / "test.md"
        result = runner.invoke(app, [
            "session", "create", "Test Session",
            "--day-type", "practice",
            "--emphasis", "legs",
            "--output", str(output)
        ])
        assert result.exit_code == 0
        assert output.exists()
        content = output.read_text()
        assert "Test Session" in content
        assert "Block A" in content

    def test_create_session_with_vault(self, tmp_path):
        """Create session with vault format."""
        output = tmp_path / "test_vault.md"
        result = runner.invoke(app, [
            "session", "create", "Test Vault",
            "--vault",
            "--vault-pos", "2:3",
            "--output", str(output)
        ])
        assert result.exit_code == 0
        content = output.read_text()
        assert "week: 2" in content
        assert "day: 3" in content

    def test_create_session_overwrite_protection(self, tmp_path):
        """Should not overwrite without --overwrite flag."""
        output = tmp_path / "test.md"
        output.write_text("existing")

        result = runner.invoke(app, [
            "session", "create", "Test",
            "--output", str(output)
        ])
        assert result.exit_code == 1
        assert "ya existe" in result.output

    def test_create_session_with_overwrite(self, tmp_path):
        """Should overwrite with --overwrite flag."""
        output = tmp_path / "test.md"
        output.write_text("existing")

        result = runner.invoke(app, [
            "session", "create", "New Content",
            "--output", str(output),
            "--overwrite"
        ])
        assert result.exit_code == 0
        assert "New Content" in output.read_text()


class TestSessionListFlow:
    """End-to-end tests for session list."""

    def test_list_sessions_empty_dir(self, tmp_path):
        """Empty directory should show no sessions."""
        result = runner.invoke(app, [
            "session", "list", "--path", str(tmp_path)
        ])
        assert result.exit_code == 0
        assert "No se encontraron" in result.output

    def test_list_sessions_with_files(self, tmp_path):
        """Directory with .md files should list them."""
        (tmp_path / "session1.md").write_text("content")
        (tmp_path / "session2.md").write_text("content")

        result = runner.invoke(app, [
            "session", "list", "--path", str(tmp_path)
        ])
        assert result.exit_code == 0
        assert "session1.md" in result.output
        assert "session2.md" in result.output


class TestPlanWeekFlow:
    """End-to-end tests for plan week command."""

    def test_plan_week_preview(self, tmp_path):
        """Preview mode should not create files."""
        result = runner.invoke(app, [
            "plan", "week", "1",
            "--output", str(tmp_path),
            "--preview"
        ])
        assert result.exit_code == 0
        assert "Vista previa" in result.output
        # No files should be created
        assert list(tmp_path.glob("*.md")) == []

    def test_plan_week_creates_files(self, tmp_path):
        """Should create 4 session files."""
        result = runner.invoke(app, [
            "plan", "week", "1",
            "--output", str(tmp_path)
        ])
        assert result.exit_code == 0
        files = list(tmp_path.glob("*.md"))
        assert len(files) == 4
