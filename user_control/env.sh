#!/usr/bin/env bash

if [[ "${BASH_SOURCE[0]}" == "$0" ]]; then
  echo "请使用：source ${BASH_SOURCE[0]}" >&2
  exit 2
fi

export X2_WS_ROOT="${X2_WS_ROOT:-$HOME/x2_ws}"
export RAICOM_ROOT="${RAICOM_ROOT:-$X2_WS_ROOT/link_u_os_competition-main/Raicom2026}"
export SIM_MUJOCO_DIR="${SIM_MUJOCO_DIR:-$RAICOM_ROOT/sim_mujoco}"
export SIM_RUNTIME_DIR="${SIM_RUNTIME_DIR:-$X2_WS_ROOT/sim_runtime}"
export ROS_RUNTIME_DIR="${ROS_RUNTIME_DIR:-$X2_WS_ROOT/ros2_runtime}"

export ROS_DOMAIN_ID="${RAICOM_ROS_DOMAIN_ID:-20}"
export ROS_LOCALHOST_ONLY=0
export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp
export ROS_LOG_DIR="${ROS_LOG_DIR:-$ROS_RUNTIME_DIR/log}"

mkdir -p \
  "$ROS_RUNTIME_DIR/build" \
  "$ROS_RUNTIME_DIR/install" \
  "$ROS_RUNTIME_DIR/log" \
  "$SIM_RUNTIME_DIR/log/simulator" \
  "$SIM_RUNTIME_DIR/log/mc"

if [[ ! -f /opt/ros/humble/setup.bash ]]; then
  echo "未找到 /opt/ros/humble/setup.bash，请先安装 ROS 2 Humble。" >&2
  return 1
fi
source /opt/ros/humble/setup.bash

aimdk_setup=""
for candidate in \
  "$RAICOM_ROOT/aimdk_msgs/share/aimdk_msgs/local_setup.bash" \
  "$RAICOM_ROOT/aimdk-aarch64-1bde262f-artifacts/install/aimdk_msgs/share/aimdk_msgs/local_setup.bash"
do
  if [[ -f "$candidate" ]]; then
    aimdk_setup="$candidate"
    break
  fi
done

if [[ -z "$aimdk_setup" ]]; then
  echo "未找到 aimdk_msgs。请先按照赛事 README 编译 aimdk_msgs。" >&2
  return 1
fi
source "$aimdk_setup"

if [[ -f "$ROS_RUNTIME_DIR/install/setup.bash" ]]; then
  source "$ROS_RUNTIME_DIR/install/setup.bash"
fi

echo "X2_WS_ROOT=$X2_WS_ROOT"
echo "RAICOM_ROOT=$RAICOM_ROOT"
echo "SIM_RUNTIME_DIR=$SIM_RUNTIME_DIR"
echo "ROS_RUNTIME_DIR=$ROS_RUNTIME_DIR"
echo "ROS_DOMAIN_ID=$ROS_DOMAIN_ID"
echo "aimdk_msgs=$aimdk_setup"
