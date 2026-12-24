#!/bin/sh
# Takes the pictures of the docs again from their recorded steps: docs/tools/reshoot.sh --help
exec python3 "$(dirname "$0")/reshoot.py" "$@"
