#!/usr/bin/env bash
set -euo pipefail
pytest
python -m expressgen validate examples/enterprise_workspace.json
python -m expressgen generate examples/enterprise_workspace.json -o /tmp/expressgen-smoke --force
