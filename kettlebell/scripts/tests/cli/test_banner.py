"""Smoke tests for the kettlebell banner module."""

import sys
from pathlib import Path

scripts_path = Path(__file__).parent.parent.parent
sys.path.insert(0, str(scripts_path))

from dataclasses import FrozenInstanceError

from rich.console import Console
from scripts.cli.banner import Command, print_welcome


class TestCommand:
    """Tests for the Command frozen dataclass."""

    def test_command_is_frozen(self):
        cmd = Command(command="test", description="desc")
        try:
            cmd.command = "changed"
            raise AssertionError("Should have raised FrozenInstanceError")
        except FrozenInstanceError:
            pass

    def test_command_stores_values(self):
        cmd = Command(command="session create", description="Crear sesion")
        assert cmd.command == "session create"
        assert cmd.description == "Crear sesion"


class TestWelcome:
    """Smoke tests for print_welcome."""

    def test_print_welcome_no_error(self):
        console = Console(record=True)
        print_welcome(console)

    def test_banner_contains_version(self):
        console = Console(record=True)
        print_welcome(console)
        output = console.export_text()
        assert "0.2.0" in output

    def test_banner_contains_commands(self):
        console = Console(record=True)
        print_welcome(console)
        output = console.export_text()
        assert "session create" in output
        assert "plan week" in output
