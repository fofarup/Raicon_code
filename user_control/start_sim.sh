#!/usr/bin/env bash
set -euo pipefail

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$script_dir/env.sh"

configuration="$SIM_RUNTIME_DIR/configuration"
if [[ ! -d "$configuration/robot" ]]; then
  echo "未找到生成后的仿真配置：$configuration" >&2
  echo "请先执行：python3 $script_dir/prepare_sim_runtime.py" >&2
  exit 1
fi

cd "$SIM_MUJOCO_DIR/bin"
exec ./start_sim.sh -c "$configuration" "$@"
