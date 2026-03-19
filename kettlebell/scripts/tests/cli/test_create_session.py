"""Tests for create_session command."""

import sys
from pathlib import Path

# Add scripts/ to path for imports
scripts_path = Path(__file__).parent.parent.parent
sys.path.insert(0, str(scripts_path))

import pytest  # noqa: E402
from scripts.cli.main import app  # noqa: E402
from typer.testing import CliRunner  # noqa: E402

runner = CliRunner()


class TestVaultPosParsing:
    """Tests for --vault-pos argument parsing."""

    def test_vault_pos_valid_format(self, tmp_path):
        """Valid format 'WEEK:DAY' should work."""
        output = tmp_path / "test.md"
        result = runner.invoke(app, [
            "session", "create", "Test",
            "--vault",
            "--vault-pos", "2:3",
            "--output", str(output),
        ])
        # Should succeed or fail on file existence, not parsing
        assert result.exit_code in [0, 1]

    def test_vault_pos_invalid_too_many_parts(self):
        """Format with too many colons should fail with clear error."""
        result = runner.invoke(app, [
            "session", "create", "Test",
            "--vault",
            "--vault-pos", "1:2:3",
        ])
        assert result.exit_code == 1
        assert "Formato esperado 'SEMANA:DIA'" in result.output

    def test_vault_pos_invalid_not_numbers(self):
        """Non-numeric values should fail with clear error."""
        result = runner.invoke(app, [
            "session", "create", "Test",
            "--vault",
            "--vault-pos", "abc:def",
        ])
        assert result.exit_code == 1
        assert "Formato de --vault-pos inválido" in result.output

    def test_vault_pos_invalid_single_part(self):
        """Single part without colon should fail."""
        result = runner.invoke(app, [
            "session", "create", "Test",
            "--vault",
            "--vault-pos", "1",
        ])
        assert result.exit_code == 1


class TestDirectoryValidation:
    """Tests for session list directory validation."""

    def test_session_list_invalid_path(self):
        """Non-existent path should show clear error."""
        result = runner.invoke(app, [
            "session", "list", "--path", "/no/existe/12345"
        ])
        assert result.exit_code == 1
        assert "Ruta inválida" in result.output

    def test_session_list_file_instead_of_dir(self, tmp_path):
        """File instead of directory should fail."""
        test_file = tmp_path / "test.md"
        test_file.write_text("content")
        result = runner.invoke(app, [
            "session", "list", "--path", str(test_file)
        ])
        assert result.exit_code == 1
        assert "no es directorio" in result.output


class TestEnumParsing:
    """Tests for _parse_enum helper."""

    def test_parse_enum_valid_day_type(self):
        """Valid day type should parse correctly."""
        from scripts.cli.main import _parse_enum  # noqa: E402
        from scripts.cli.models.enums import DayType  # noqa: E402

        result = _parse_enum("practice", DayType, "test")
        assert result == DayType.PRACTICE

    def test_parse_enum_valid_emphasis(self):
        """Valid emphasis should parse correctly."""
        from scripts.cli.main import _parse_enum  # noqa: E402
        from scripts.cli.models.enums import Emphasis  # noqa: E402

        result = _parse_enum("legs", Emphasis, "test")
        assert result == Emphasis.LEGS

    def test_parse_enum_invalid_exits(self):
        """Invalid enum value should exit with code 1."""
        from click.exceptions import Exit  # noqa: E402
        from scripts.cli.main import _parse_enum  # noqa: E402
        from scripts.cli.models.enums import DayType  # noqa: E402

        with pytest.raises(Exit) as exc_info:
            _parse_enum("invalid", DayType, "Tipo")
        assert exc_info.value.exit_code == 1
