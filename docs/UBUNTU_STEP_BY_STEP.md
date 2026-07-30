# Ubuntu 22.04 逐步操作教程

> `sim-control` 分支当前请以
> [`../user_control/README.md`](../user_control/README.md) 为准。本文保留的是
> `main` 分支的完整地图工具与真机教程，其中的旧构建目录不用于本分支的
> 首次仿真控制。

本文从“已经装好 Ubuntu 22.04 和 ROS 2 Humble”开始，说明如何部署赛事仿真包、加入比赛地图、运行官方示例，以及连接 X2 真机。

## 0. 准备文件

需要两个文件：

1. 赛事资料：`link_u_os_competition-main.tar.gz`
2. 本项目：从 GitHub 克隆，或使用 `x2_competition_ws.tar.gz`

建议把赛事资料放到：

```text
~/Downloads/link_u_os_competition-main.tar.gz
```

所有命令均在 Ubuntu 终端执行。

## 1. 检查系统

```bash
lsb_release -a
uname -m
echo "$XDG_SESSION_TYPE"
echo "$ROS_DISTRO"
```

预期：

```text
Ubuntu 22.04
x86_64
x11
humble
```

如果 `ROS_DISTRO` 为空：

```bash
source /opt/ros/humble/setup.bash
```

安装赛事仿真常用依赖：

```bash
sudo apt update
sudo apt install -y \
  python3-colcon-common-extensions \
  python3-rosdep \
  ros-humble-grid-map-msgs \
  ros-humble-grid-map-ros \
  ros-humble-rmw-cyclonedds-cpp \
  libgflags-dev \
  libscrypt-dev \
  liboctomap-dev \
  liborocos-kdl-dev \
  libacl1-dev
```

首次使用 rosdep：

```bash
sudo rosdep init
rosdep update
```

如果提示 rosdep 已经初始化，只需要运行：

```bash
rosdep update
```

## 2. 解压赛事环境

```bash
mkdir -p ~/x2_ws
tar -xzf ~/Downloads/link_u_os_competition-main.tar.gz -C ~/x2_ws
```

设置路径：

```bash
export RAICOM_ROOT="$HOME/x2_ws/link_u_os_competition-main/Raicom2026"
```

检查三个核心目录：

```bash
test -d "$RAICOM_ROOT/sim_mujoco" && echo "sim_mujoco OK"
test -d "$RAICOM_ROOT/mc" && echo "mc OK"
test -d "$RAICOM_ROOT/aimdk-aarch64-1bde262f-artifacts" && echo "AimDK artifacts OK"
```

为了以后新终端继续使用，可以加入 `~/.bashrc`：

```bash
echo 'export RAICOM_ROOT="$HOME/x2_ws/link_u_os_competition-main/Raicom2026"' \
  >> ~/.bashrc
source ~/.bashrc
```

## 3. 构建赛事 aimdk_msgs

```bash
cd "$RAICOM_ROOT/aimdk-aarch64-1bde262f-artifacts"
source /opt/ros/humble/setup.bash
colcon build --packages-select aimdk_msgs
```

按照赛事压缩包的目录约定复制消息包：

```bash
cp -r install/aimdk_msgs "$RAICOM_ROOT/"
```

验证：

```bash
source "$RAICOM_ROOT/aimdk_msgs/share/aimdk_msgs/local_setup.bash"
ros2 interface show aimdk_msgs/srv/GetMcAction
```

如果 `$RAICOM_ROOT/aimdk_msgs` 已经存在，不要反复覆盖；先确认它与当前赛事包版本一致。

## 4. 获取“睿抗代码”项目

后续所有命令统一使用项目路径：

```text
~/x2_ws/x2_competition_ws
```

使用 GitHub：

```bash
mkdir -p ~/x2_ws
git clone https://github.com/fofarup/Raicon_code.git \
  ~/x2_ws/x2_competition_ws
```

如果当前 Git/终端不能正确处理中文仓库地址，可以从 GitHub 页面下载 ZIP，再解压并命名为：

```text
~/x2_ws/x2_competition_ws
```

也可以解压项目附件：

```bash
mkdir -p ~/x2_ws
tar -xzf ~/Downloads/x2_competition_ws.tar.gz -C ~/x2_ws
```

## 5. 构建比赛地图环境包

```bash
cd ~/x2_ws/x2_competition_ws
source /opt/ros/humble/setup.bash
rosdep install --from-paths src --ignore-src -r -y
colcon build --symlink-install
source install/setup.bash
```

验证 ROS 包：

```bash
ros2 pkg prefix x2_competition_bringup
ros2 pkg executables x2_competition_bringup
```

应该看到：

```text
x2_competition_bringup prepare_sim_configuration
x2_competition_bringup waypoint_markers
```

## 6. 生成比赛地图配置

本项目不会直接覆盖赛事 SDK，而是复制一份基础配置再加入地图附件：

```bash
source ~/x2_ws/x2_competition_ws/install/setup.bash

ros2 run x2_competition_bringup prepare_sim_configuration \
  --base-config "$RAICOM_ROOT/sim_mujoco/configuration" \
  --output "$HOME/x2_competition_generated/configuration"
```

检查：

```bash
test -f \
  "$HOME/x2_competition_generated/configuration/robot/lx2501_3_t2d5/model_info/scene.xml" \
  && echo "competition scene OK"
```

如果提示输出目录已经存在，这是保护机制。需要重新生成时使用一个新目录，例如：

```bash
ros2 run x2_competition_bringup prepare_sim_configuration \
  --base-config "$RAICOM_ROOT/sim_mujoco/configuration" \
  --output "$HOME/x2_competition_generated_v2/configuration"
```

## 7. 启动 MuJoCo 比赛场景

终端 1：

```bash
export ROS_DOMAIN_ID=20
export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp

cd "$RAICOM_ROOT/sim_mujoco/bin"
./start_sim.sh -c "$HOME/x2_competition_generated/configuration"
```

仿真窗口中应该出现：

- START 起点；
- I1、I2 交互区；
- WORK 工作区；
- 桌子和杯子；
- 场外标志牌。

如果第一次启动时提示选择机器人，选择：

```text
lx2501_3_t2d5
```

## 8. 启动仿真运动控制 MC

终端 2：

```bash
export ROS_DOMAIN_ID=20
export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp
source /opt/ros/humble/setup.bash
source "$RAICOM_ROOT/aimdk_msgs/share/aimdk_msgs/local_setup.bash"

cd "$RAICOM_ROOT/mc/bin"
./em_run.sh
```

保持终端 1 和终端 2 均在运行。

## 9. 检查仿真通信

终端 3：

```bash
export ROS_DOMAIN_ID=20
export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp
source /opt/ros/humble/setup.bash
source "$RAICOM_ROOT/aimdk_msgs/share/aimdk_msgs/local_setup.bash"
```

检查：

```bash
ros2 node list
ros2 topic list | grep /aima
ros2 service list | grep /aimdk
```

查询机器人模式：

```bash
cd "$RAICOM_ROOT/example/py"
python3 get_mode.py
```

或者使用已构建的官方 AimDK 示例：

```bash
ros2 run py_examples get_mc_action
```

## 10. 让仿真机器人站立

先切换到关节位控站立：

```bash
ros2 run py_examples set_mc_action JD
```

再切换到稳定站立：

```bash
ros2 run py_examples set_mc_action SD
```

根据赛事仿真说明，在切入 `SD` 后点击 MuJoCo 窗口的 Reset。

再次查询：

```bash
ros2 run py_examples get_mc_action
```

预期包含：

```text
STAND_DEFAULT
```

## 11. 在仿真中测试挥手

```bash
ros2 run py_examples preset_motion_client
```

右手挥手输入：

```text
area = 2
motion = 1002
```

## 12. 在仿真中测试行走

先注册输入源：

```bash
ros2 run py_examples set_mc_input_source
ros2 run py_examples get_current_input_source
```

键盘控制：

```bash
ros2 run py_examples keyboard
```

```text
W/S：前后
A/D：侧移
Q/E：转向
Space：立即把目标速度归零
Esc：退出
```

不要先在真机运行压缩包中的 `zone1.py`。该脚本采用固定速度和固定时间，没有地图定位与闭环停止。

## 13. 在 RViz2 中查看点位

终端 4：

```bash
source /opt/ros/humble/setup.bash
source ~/x2_ws/x2_competition_ws/install/setup.bash

ros2 launch x2_competition_bringup \
  competition_environment.launch.py profile:=mujoco
```

启动 RViz2：

```bash
rviz2
```

添加：

```text
MarkerArray
```

话题：

```text
/competition/waypoints
```

仿真点位配置文件：

```text
~/x2_ws/x2_competition_ws/src/x2_competition_bringup/config/competition_waypoints.yaml
```

## 14. 从仿真切换到真机

不要同时让仿真 MC 和真机出现在同一个 ROS 2 域中。

先在仿真终端按 `Ctrl+C` 停止：

1. 控制示例；
2. `mc/em_run.sh`；
3. `sim_mujoco/start_sim.sh`。

新开终端，连接机器人有线网口并测试：

```bash
ping -c 4 10.0.1.41
```

进入你实际安装的 AimDK：

```bash
cd /path/to/your/aimdk
source /opt/ros/humble/setup.bash
source install/setup.bash
```

检查当前变量：

```bash
echo "$ROS_DOMAIN_ID"
echo "$RMW_IMPLEMENTATION"
```

真机使用赛事/机器人 SDK 的实际配置，不要无条件设置 `ROS_DOMAIN_ID=20`。

查询真机状态：

```bash
ros2 run py_examples get_mc_action
```

在真机状态查询成功以前，不执行模式切换、动作或速度控制。

## 15. 真机第一次动作

必须满足：

- 机器人已经立起且双脚着地；
- 周围至少留出安全空间；
- 有人位于机器人旁并掌握急停；
- 机器人电量正常；
- 当前没有其他程序发送控制命令。

执行：

```bash
ros2 run py_examples set_mc_action JD
ros2 run py_examples set_mc_action SD
ros2 run py_examples get_mc_action
```

确认 `STAND_DEFAULT` 后：

```bash
ros2 run py_examples preset_motion_client
```

输入右手挥手：

```text
2
1002
```

## 16. 真机建立比赛地图

检查 SLAM 接口：

```bash
ros2 topic info /integrated_command
ros2 service type /aimdk_5Fmsgs/srv/GetStoredMapByName
```

接口不存在时停止，不要自己复制 MuJoCo XML到机器人。官方 SLAM 默认可能未启用，需要赛事方或智元支持开启。

开始建图：

```bash
ros2 topic pub --once /integrated_command std_msgs/msg/String \
  "{data: 'start_mapping'}"
```

让机器人低速、完整走过实际比赛场地，然后保存：

```bash
ros2 topic pub --once /integrated_command std_msgs/msg/String \
  "{data: 'stop_mapping:raicom2026_competition'}"
```

在机器人 PC2 上只读查询地图：

```bash
sqlite3 /agibot/data/var/MapManagerModule/map.db \
  "SELECT * FROM map;"
```

记录：

- `map_name`
- `map_id`
- `map_path`
- `grid_map_info.txt` 的重定位原点

## 17. 标定真机比赛点位

编辑：

```bash
nano \
  ~/x2_ws/x2_competition_ws/src/x2_competition_bringup/config/competition_waypoints.yaml
```

填写：

```yaml
profiles:
  real_robot:
    map_id: 你的真实地图ID
    relocalization_origin_pixels:
      u: 实际像素u
      v: 实际像素v
    waypoints:
      start:
        x: 实际米制坐标
        y: 实际米制坐标
        yaw: 实际朝向
```

依次标定：

- `start`
- `interaction_1`
- `interaction_2`
- `work`
- `pre_grasp`

修改后重新构建：

```bash
cd ~/x2_ws/x2_competition_ws
colcon build --symlink-install
source install/setup.bash
```

## 18. 地图获取、重定位和导航

官方 `get_map.py` 默认使用 `test_map`，需要把地图名称改成：

```text
raicom2026_competition
```

运行：

```bash
ros2 run py_examples get_map
```

官方 `relocate.py` 中的 `map_id` 和像素坐标是演示值，替换成现场值后：

```bash
ros2 run py_examples relocate
```

收到以下话题说明重定位产生了定位结果：

```text
/slam/lidar_odom
```

导航组件启用后：

```bash
ros2 run py_examples navigation
```

输入真实 `map_id`、目标点和最大速度。不要把 MuJoCo 的坐标直接填入真机导航。

## 19. 每次训练前的检查清单

```text
[ ] 仿真和真机没有同时处于同一 ROS 域
[ ] source 了正确的 AimDK
[ ] 能查询 GetMcAction
[ ] 机器人周围安全
[ ] 模式转换顺序正确
[ ] 当前输入源正确
[ ] 速度结束时归零
[ ] SLAM map_id 与当前地图一致
[ ] 所有服务调用有超时、重试和结果检查
```

## 20. 常见故障

### 看得到机器人但没有比赛地图

只启动了 AimDK 或原始 `sim_mujoco`。重新生成配置，并使用：

```bash
./start_sim.sh -c "$HOME/x2_competition_generated/configuration"
```

### 看不到 ROS节点

仿真各终端检查：

```bash
echo "$ROS_DOMAIN_ID"
echo "$RMW_IMPLEMENTATION"
```

应该一致：

```text
20
rmw_cyclonedds_cpp
```

### 找不到 aimdk_msgs

```bash
source /opt/ros/humble/setup.bash
source "$RAICOM_ROOT/aimdk_msgs/share/aimdk_msgs/local_setup.bash"
```

### `prepare_sim_configuration` 提示输出已存在

这是防覆盖保护。选择新的输出目录，不要直接删除或覆盖正在使用的配置。

### 真机没有 SLAM接口

SLAM 是选装模块且默认可能关闭，需要联系赛事方或智元支持。
