#!/usr/bin/env bash
set -euo pipefail

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$script_dir/env.sh"

source_base="${1:-$X2_WS_ROOT/x2_competition_ws/src}"
if [[ ! -d "$source_base" ]]; then
  echo "ROS 2 源码目录不存在：$source_base" >&2
  echo "也可以把其他源码目录作为第一个参数传入。" >&2
  exit 1
fi

colcon --log-base "$ROS_RUNTIME_DIR/log" build \
  --base-paths "$source_base" \
  --build-base "$ROS_RUNTIME_DIR/build" \
  --install-base "$ROS_RUNTIME_DIR/install" \
  --symlink-install

echo "构建完成，请执行："
echo "source \"$ROS_RUNTIME_DIR/install/setup.bash\""
