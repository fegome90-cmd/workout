"""Tests for custom exceptions."""

import sys
from pathlib import Path

scripts_path = Path(__file__).parent.parent.parent
sys.path.insert(0, str(scripts_path))

from scripts.cli.exceptions import (  # noqa: E402
    SessionGenerationError,
    TitleValidationError,
    WeightValidationError,
)


class TestWeightValidationError:
    """Tests for WeightValidationError."""

    def test_error_message_format(self):
        """Error message should show weight progression."""
        err = WeightValidationError(pair=24, single=20, heavy=32)

        assert "24" in str(err)
        assert "20" in str(err)
        assert "32" in str(err)
        assert "orden ascendente" in str(err)

    def test_error_stores_weights(self):
        """Error should store weight values."""
        err = WeightValidationError(pair=16, single=24, heavy=20)

        assert err.pair == 16
        assert err.single == 24
        assert err.heavy == 20


class TestTitleValidationError:
    """Tests for TitleValidationError."""

    def test_error_message(self):
        """Error should store message."""
        err = TitleValidationError("Título inválido")
        assert "Título inválido" in str(err)


class TestSessionGenerationError:
    """Tests for SessionGenerationError."""

    def test_error_with_details(self):
        """Error with details should format correctly."""
        err = SessionGenerationError("Fallo", "Detalles del error")
        assert "Fallo" in str(err)
        assert "Detalles" in str(err)

    def test_error_without_details(self):
        """Error without details should show only message."""
        err = SessionGenerationError("Fallo simple")
        assert str(err) == "Fallo simple"
