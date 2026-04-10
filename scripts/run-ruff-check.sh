#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

DIFF_RANGE="${BR_DIFF_RANGE:-main...HEAD}"
mapfile -t files < <(git diff --name-only "$DIFF_RANGE" -- 'kettlebell/**/*.py' ':(exclude)kettlebell/scripts/tests/**' ':(exclude)kettlebell/.venv/**')

if [ ${#files[@]} -eq 0 ]; then
  echo "All checks passed!"
  exit 0
fi

cd kettlebell
uv run ruff check "${files[@]/#kettlebell\//}"
