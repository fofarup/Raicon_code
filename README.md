# X2 2026 睿抗智慧养老比赛环境

这个 ROS 2 工作空间从 `link_u_os_competition-main.tar.gz` 中提取并封装了睿抗 2026 智慧养老组的 MuJoCo 比赛场景，同时提供：

- 不修改原始 `sim_mujoco` 的场景配置生成工具；
- 比赛区域和物体坐标配置；
- RViz2 比赛点位标记节点；
- 仿真、真机建图、重定位及 AimDK 官方例程控制指南。

## 重要区别

压缩包中的“比赛地图”是 MuJoCo 场景，不是可以直接导入真机的 SLAM 栅格地图：

```text
MuJoCo room.xml / scene.xml
        │
        ├─ 仿真环境：可以直接复用
        │
        └─ 真机导航：不能直接使用
                       必须让真机在实际场地重新建图
```

仿真中的坐标只适合作为布局参考。真机地图的 `map_id`、重定位像素坐标和导航目标坐标必须现场标定。

## 目录

```text
x2_competition_ws/
├── README.md
└── src/
    └── x2_competition_bringup/
        ├── config/competition_waypoints.yaml
        ├── docs/CONTROL_GUIDE.md
        ├── launch/competition_environment.launch.py
        ├── mujoco_overlay/
        └── x2_competition_bringup/
```

## 在 Ubuntu 22.04 上构建

本文统一假定项目存放在 `~/x2_ws/x2_competition_ws`：

```bash
cd ~/x2_ws/x2_competition_ws
source /opt/ros/humble/setup.bash
rosdep install --from-paths src --ignore-src -r -y
colcon build --symlink-install
source install/setup.bash
```

## 生成包含比赛地图的仿真配置

先确认原压缩包中的 `sim_mujoco` 已经解压，例如：

```text
~/x2_ws/link_u_os_competition-main/Raicom2026/sim_mujoco
```

生成一份独立配置，不覆盖官方文件：

```bash
source ~/x2_ws/x2_competition_ws/install/setup.bash

ros2 run x2_competition_bringup prepare_sim_configuration \
  --base-config ~/x2_ws/link_u_os_competition-main/Raicom2026/sim_mujoco/configuration \
  --output ~/x2_competition_generated/configuration
```

启动带比赛地图的 MuJoCo：

```bash
export ROS_DOMAIN_ID=20
export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp

cd ~/x2_ws/link_u_os_competition-main/Raicom2026/sim_mujoco/bin
./start_sim.sh -c ~/x2_competition_generated/configuration
```

另开终端启动仿真运动控制模块：

```bash
export ROS_DOMAIN_ID=20
source /opt/ros/humble/setup.bash
source ~/x2_ws/link_u_os_competition-main/Raicom2026/aimdk_msgs/share/aimdk_msgs/local_setup.bash

cd ~/x2_ws/link_u_os_competition-main/Raicom2026/mc/bin
./em_run.sh
```

> `ROS_DOMAIN_ID=20` 来自压缩包提供的仿真 Docker 环境。连接真机时使用真机 SDK 的实际配置，不要盲目强制设置为 20。

## 查看比赛点位

```bash
source ~/x2_ws/x2_competition_ws/install/setup.bash
ros2 launch x2_competition_bringup competition_environment.launch.py profile:=mujoco
```

在 RViz2 中添加 `MarkerArray`，话题选择：

```text
/competition/waypoints
```

真机配置模板：

```bash
ros2 launch x2_competition_bringup competition_environment.launch.py profile:=real_robot
```

在填写 `real_robot` 的实测坐标前，该配置不会发布虚假的真机目标点。

## 控制机器人

详细步骤见：

- [Ubuntu 从解压到运行的逐步教程](docs/UBUNTU_STEP_BY_STEP.md)
- [仿真与真机控制指南](src/x2_competition_bringup/docs/CONTROL_GUIDE.md)

## GitHub 附件说明

仓库已经包含运行比赛场景所需的轻量附件：

- `scene.xml`、`room.xml`
- 起点、交互区、工作区和标志牌贴图
- 桌子、椅子和杯子模型
- 仿真点位及真机标定模板

原始 `link_u_os_competition-main.tar.gz`、`mc`、`sim_mujoco` 和完整
AimDK 预编译产物体积较大，不重复上传。使用时仍需从赛事资料包获得这些
基础运行程序。
