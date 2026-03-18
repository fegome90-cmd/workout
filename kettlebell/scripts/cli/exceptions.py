"""Custom exceptions for CLI commands."""


class SessionGenerationError(Exception):
    """Error específico para fallos en generación de sesión."""

    def __init__(self, message: str, details: str | None = None):
        self.message = message
        self.details = details
        super().__init__(self.message)

    def __str__(self) -> str:
        if self.details:
            return f"{self.message}: {self.details}"
        return self.message


class WeightValidationError(ValueError):
    """Error cuando pesos no cumplen orden lógico.

    Los pesos deben seguir la progresión: pair <= single <= heavy
    """

    def __init__(self, pair: int, single: int, heavy: int):
        self.pair = pair
        self.single = single
        self.heavy = heavy
        message = (
            f"Pesos deben estar en orden ascendente: "
            f"pair({pair}) <= single({single}) <= heavy({heavy})"
        )
        super().__init__(message)


class TitleValidationError(ValueError):
    """Error cuando el título no es válido."""

    def __init__(self, message: str):
        self.message = message
        super().__init__(message)


class FileExistsError(Exception):
    """Error cuando el archivo ya existe y no se quiere sobrescribir."""

    def __init__(self, path: str):
        self.path = path
        message = f"El archivo ya existe: {path}. Usa --overwrite para reemplazarlo."
        super().__init__(message)
