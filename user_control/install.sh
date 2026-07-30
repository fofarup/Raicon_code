#!/usr/bin/env bash
set -euo pipefail

source_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
x2_ws_root="${X2_WS_ROOT:-$HOME/x2_ws}"
target_dir="$x2_ws_root/link_u_os_competition-main/Raicom2026/user_control"

mkdir -p "$target_dir"

if [[ "$source_dir" != "$target_dir" ]]; then
  install -m 644 "$source_dir/README.md" "$target_dir/README.md"
  install -m 755 \
    "$source_dir/prepare_sim_runtime.py" \
    "$source_dir/safe_forward.py" \
    "$source_dir/env.sh" \
    "$source_dir/start_sim.sh" \
    "$source_dir/start_mc.sh" \
    "$source_dir/run_first_test.sh" \
    "$source_dir/build_ros2_runtime.sh" \
    "$source_dir/install.sh" \
    "$target_dir/"
fi

chmod +x "$target_dir"/*.sh "$target_dir"/*.py

echo "控制工具已安装到：$target_dir"
echo "下一步："
echo "  source \"$target_dir/env.sh\""
echo "  python3 \"$target_dir/prepare_sim_runtime.py\""
