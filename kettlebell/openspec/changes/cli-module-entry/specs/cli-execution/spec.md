# Spec: CLI Execution (`cli-execution`)
This capability defines how the CLI behaves when executed as a package.

## Scenarios

### Scenario 1: Running the CLI via package invocation
```gherkin
Given the `kettlebell` environment is activated
When the user executes `uv run python -m scripts.cli`
Then the help interface of the Typer application should be printed to the terminal
And the command usage should say `python -m scripts.cli [OPTIONS] COMMAND [ARGS]...` instead of a long obscure path
```

### Scenario 2: Invoking a specific command
```gherkin
Given the `kettlebell` environment is activated
When the user executes `uv run python -m scripts.cli session create --help`
Then the specific help interface for `session create` should be generated
```
