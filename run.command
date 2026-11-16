#!/bin/zsh
cd "$(dirname "$0")" || exit 1
uv run run.py
read "?Press Enter to close."
