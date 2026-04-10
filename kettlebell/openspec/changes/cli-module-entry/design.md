# Technical Design: CLI Module Entry

## Architecture
We will use standard Python package mechanics. By adding `__main__.py` to the `scripts/cli` directory, Python knows how to execute the package directly when using the `-m` flag.

## Required Changes
`scripts/cli/__main__.py` [NEW]
- Import `app` from `scripts.cli.main`
- Execute `app(prog_name="python -m scripts.cli")` to explicitly set the command prefix in help outputs.

## Decisions

### Setting `prog_name` explicitly
We are choosing to override `prog_name` inside `app(...)`. 
*Why?* Because by default, Typer might infer the program name as `__main__.py`. Passing `"python -m scripts.cli"` manually ensures that `--help` shows the correct usage line visually.
