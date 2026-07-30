#!/usr/bin/env bash
set -euo pipefail

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$script_dir/env.sh"

official_examples="$RAICOM_ROOT/example/py"
for required in get_mode.py set_mode.py; do
  if [[ ! -f "$official_examples/$required" ]]; then
    echo "缺少官方例程：$official_examples/$required" >&2
    exit 1
  fi
done

ros2 daemon stop >/dev/null 2>&1 || true

wait_for_ros_name() {
  local kind="$1"
  local name="$2"
  local attempt
  for attempt in {1..10}; do
    if ros2 "$kind" list | grep -Fxq "$name"; then
      return 0
    fi
    sleep 1
  done
  echo "等待超时，未发现 ROS 2 $kind：$name" >&2
  return 1
}

echo "=== 0. 检查仿真 MC 通信 ==="
wait_for_ros_name service "/aimdk_5Fmsgs/srv/GetMcAction"
wait_for_ros_name service "/aimdk_5Fmsgs/srv/SetMcAction"
wait_for_ros_name service "/aimdk_5Fmsgs/srv/SetMcInputSource"

echo "=== 1. 查询当前模式 ==="
python3 "$official_examples/get_mode.py"

echo "=== 2. 切换到 JD ==="
python3 "$official_examples/set_mode.py" JD
sleep 2

echo "=== 3. 切换到 SD ==="
python3 "$official_examples/set_mode.py" SD

echo
echo "请在 MuJoCo 窗口点击 Reset。"
read -r -p "确认机器人已经稳定站立后，按 Enter 继续；Ctrl+C 取消："

echo "=== 4. 切换到 LD ==="
python3 "$official_examples/set_mode.py" LD
sleep 2

echo
echo "机器人将以 0.10 m/s 前进 1 秒，随后连续发送零速度。"
read -r -p "确认仿真区域安全后，按 Enter 开始；Ctrl+C 取消："

python3 "$script_dir/safe_forward.py" \
  --simulation \
  --speed 0.10 \
  --duration 1.0

echo "=== 5. 返回 SD 并查询状态 ==="
python3 "$official_examples/set_mode.py" SD
python3 "$official_examples/get_mode.py"

echo "首次仿真控制验证完成。"
