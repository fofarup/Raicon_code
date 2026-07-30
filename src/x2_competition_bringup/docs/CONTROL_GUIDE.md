# X2 仿真与真机控制指南

> `sim-control` 分支的首次仿真控制请使用仓库根目录下的
> `user_control/README.md`。本文是 `main` 分支原有的进阶参考。

## 1. 先确认运行对象

| 对象 | 需要启动的组件 | 地图 |
|---|---|---|
| MuJoCo 仿真 | `sim_mujoco` + `mc` + `aimdk_msgs` | 本包的 MuJoCo 场景 |
| X2 真机 | 机器人原生系统 + AimDK | 真机 SLAM 建立的地图 |

AimDK SDK 本身不包含 MuJoCo 比赛场景。只启动 AimDK 并不会出现比赛地图。

## 2. 仿真启动顺序

终端 1：启动比赛场景。

```bash
export ROS_DOMAIN_ID=20
export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp

cd ~/x2_ws/link_u_os_competition-main/Raicom2026/sim_mujoco/bin
./start_sim.sh -c ~/x2_competition_generated/configuration
```

终端 2：启动仿真 MC。

```bash
export ROS_DOMAIN_ID=20
export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp
source /opt/ros/humble/setup.bash
source ~/x2_ws/link_u_os_competition-main/Raicom2026/aimdk_msgs/share/aimdk_msgs/local_setup.bash

cd ~/x2_ws/link_u_os_competition-main/Raicom2026/mc/bin
./em_run.sh
```

终端 3：检查服务。

```bash
export ROS_DOMAIN_ID=20
source /opt/ros/humble/setup.bash
source ~/x2_ws/link_u_os_competition-main/Raicom2026/aimdk_msgs/share/aimdk_msgs/local_setup.bash

ros2 service list | grep aimdk
ros2 topic list | grep aima
```

仿真进入 `SD` 后，按压缩包说明点击 MuJoCo 的 Reset。

## 3. 真机连接前检查

机器人和上位机使用有线连接：

```bash
ping -c 4 10.0.1.41
```

加载实际 AimDK：

```bash
cd /path/to/aimdk
source /opt/ros/humble/setup.bash
source install/setup.bash
```

确认可以看到服务：

```bash
ros2 service list | grep GetMcAction
ros2 topic list | grep /aima/mc
```

真机的 `ROS_DOMAIN_ID` 以赛事 SDK 环境为准，不要照搬仿真的 `20`。

## 4. 官方例程：查询机器人状态

Python：

```bash
ros2 run py_examples get_mc_action
```

C++：

```bash
ros2 run examples get_mc_action
```

正常输出会包含：

```text
Mode name: PASSIVE_DEFAULT
Mode status: ...
```

如果服务调用偶发超时，应按照官方例程保留异常处理和快速重试，不要无限高频调用。

## 5. 官方例程：切换模式

动作前确保：

- 机器人已经立起；
- 双脚完全着地；
- 周围没有人和障碍物；
- 有人手持遥控器并准备急停。

按模式转换顺序执行：

```bash
ros2 run py_examples set_mc_action JD
ros2 run py_examples set_mc_action SD
```

再次确认：

```bash
ros2 run py_examples get_mc_action
```

应看到 `STAND_DEFAULT`。

不要跨越模式转换图直接从任意模式跳到 `SD`。

## 6. 官方例程：预设动作

进入稳定站立后：

```bash
ros2 run py_examples preset_motion_client
```

右手挥手：

```text
area = 2
motion = 1002
```

常用比赛动作：

| 动作 | motion | area |
|---|---:|---:|
| 左手挥手 | 1002 | 1 |
| 右手挥手 | 1002 | 2 |
| 左手敬礼 | 1013 | 1 |
| 右手敬礼 | 1013 | 2 |
| 双手打叉 | 3009 | 11 |

## 7. 官方例程：速度控制

走跑控制话题：

```text
/aima/mc/locomotion/velocity
```

消息中的三个速度：

```text
forward_velocity：前后，单位 m/s
lateral_velocity：左右，单位 m/s
angular_velocity：旋转，单位 rad/s
```

必须先注册自定义输入源：

```bash
ros2 run py_examples set_mc_input_source
ros2 run py_examples get_current_input_source
```

然后才运行：

```bash
ros2 run py_examples mc_locomotion_velocity
```

或者键盘示例：

```bash
ros2 run py_examples keyboard
```

键位：

```text
W/S：前后
A/D：侧移
Q/E：旋转
Space：速度归零
Esc：退出
```

注意：

- 先在 MuJoCo 中验证；
- 真机初次测试使用空旷区域；
- 持续发送速度命令，结束时连续发送零速度；
- 不要直接运行压缩包中的 `zone1.py` 控制真机，它使用固定速度和固定 12 秒时长，没有定位闭环；
- 输入源会与遥控器等原生控制源竞争，必须确认当前控制源；
- 机器人静止起步存在速度门限，门限可能随固件变化。

## 8. 真机建立比赛地图

官方 SLAM 是选装模块，默认可能未开启。先检查：

```bash
ros2 topic info /integrated_command
ros2 service type /aimdk_5Fmsgs/srv/GetStoredMapByName
```

如果接口不存在，需要赛事方或智元技术支持启用 SLAM/导航组件。

开始建图：

```bash
ros2 topic pub --once /integrated_command std_msgs/msg/String \
  "{data: 'start_mapping'}"
```

机器人完整走过场地后停止并保存：

```bash
ros2 topic pub --once /integrated_command std_msgs/msg/String \
  "{data: 'stop_mapping:raicom2026_competition'}"
```

查询地图数据库（在机器人上只读执行）：

```bash
sqlite3 /agibot/data/var/MapManagerModule/map.db \
  "SELECT * FROM map;"
```

记录：

- `map_name`
- `map_id`
- 地图 PNG 路径
- `grid_map_info.txt` 中的重定位像素原点

然后填写：

```text
config/competition_waypoints.yaml
profiles.real_robot
```

## 9. 地图获取和重定位例程

官方 `get_map.py` 示例默认请求 `test_map`。使用前把代码中的地图名称改为：

```text
raicom2026_competition
```

运行：

```bash
ros2 run py_examples get_map
```

官方 `relocate.py` 示例包含演示用的硬编码 `map_id` 和像素坐标，必须替换成现场地图值后才能运行：

```bash
ros2 run py_examples relocate
```

重定位成功的判断是收到：

```text
/slam/lidar_odom
```

特别注意：`/relocalization_pose` 使用的是地图像素坐标，不是 MuJoCo 米制坐标。

## 10. 导航例程

SDK 中的导航示例向以下话题发送任务：

```text
/aima/te/pnc_task_request
```

运行：

```bash
ros2 run py_examples navigation
```

开始导航前必须填写真实：

- `map_id`
- 目标点 `x/y`
- 目标朝向四元数
- 到达半径
- 最大速度

只有赛事真机已经启用 PNC/导航模块时该例程才有效。MuJoCo 场景坐标不能直接填入真机导航例程。

## 11. 建议开发顺序

1. 在仿真中查询模式。
2. 在仿真中完成 `JD → SD`。
3. 在仿真中完成挥手。
4. 在仿真中使用键盘小范围运动。
5. 真机只做状态查询。
6. 真机安全完成一次挥手。
7. 确认 SLAM/导航组件已开放。
8. 真机建图并测量比赛点位。
9. 使用重定位和导航例程。
10. 最后再把六个任务串成状态机。
