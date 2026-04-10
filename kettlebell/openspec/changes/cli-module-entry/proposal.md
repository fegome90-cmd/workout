# Proposal: Python Module Entry Point (`__main__.py`)

## Intent
Allow the `kettlebell` CLI to be natively executed as a standard Python package using `python -m scripts.cli`.

## Motivation
Currently, attempting to execute the package directly throws `No module named scripts.cli.__main__; 'scripts.cli' is a package and cannot be directly executed`. This violates common Python CLI conventions and forces developers to type longer, non-intuitive commands (e.g. referencing `main.py`).

## Proposed Approach
We will add a simple `__main__.py` file to the `scripts/cli/` directory. This file will simply import the existing Typer app from `scripts.cli.main` and execute it, properly configuring the `prog_name` so the `--help` outputs show the expected invocation pattern.

## Capabilities

We will define the following capability:
1. `cli-execution` - The ability to natively run the Typer application via a package module invocation.
