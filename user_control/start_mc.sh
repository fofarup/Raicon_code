#!/usr/bin/env bash
set -euo pipefail

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$script_dir/env.sh"

export LOG_PATH="$SIM_RUNTIME_DIR/log/mc"
mkdir -p "$LOG_PATH"

cd "$RAICOM_ROOT/mc/bin"
exec ./em_run.sh "$@"
