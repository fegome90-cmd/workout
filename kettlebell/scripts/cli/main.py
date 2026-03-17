"""Entry point for kb CLI."""

import typer

from scripts.cli.commands.create_session import create_session

app = typer.Typer(help="CLI para generar rutinas con estructura estilo redditor.")
app.command("create")(create_session)

if __name__ == "__main__":
    app()
