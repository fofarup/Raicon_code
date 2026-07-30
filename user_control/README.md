# X2 比赛仿真首次控制

本目录只用于 `link_u_os_competition-main` 中的 MuJoCo 仿真。它保留官方
`example/py` 不变，使用官方 `get_mode.py`、`set_mode.py`，并提供一个
受限的 `localmotion.py` 安全版本。

## 1. 固定目录结构

```text
~/x2_ws/
├── link_u_os_competition-main/
│   └── Raicom2026/
│       ├── sim_mujoco/
│       ├── mc/
│       ├── example/py/
│       └── user_control/
├── x2_competition_ws/
├── ros2_runtime/
│   ├── build/
│   ├── install/
│   └── log/
└── sim_runtime/
    ├── configuration/
    └── log/
        ├── simulator/
        └── mc/
```

所有生成文件和日志均位于 `~/x2_ws`，不会在 `~` 下生成
`build/`、`install/`、`log/` 或 `x2_competition_generated/`。

## 2. 获取 `sim-control` 分支

如果项目已经克隆到 Ubuntu：

```bash
cd ~/x2_ws/x2_competition_ws
git fetch origin
git switch sim-control
```

安装控制工具到赛事目录：

```bash
cd ~/x2_ws/x2_competition_ws
bash user_control/install.sh
```

实际运行目录是：

```text
~/x2_ws/link_u_os_competition-main/Raicom2026/user_control
```

## 3. 准备独立仿真配置

```bash
cd ~/x2_ws/link_u_os_competition-main/Raicom2026/user_control
source ./env.sh
python3 ./prepare_sim_runtime.py
```

该命令会：

1. 从官方 `sim_mujoco/configuration` 复制配置；
2. 验证 `scene.xml` 确实加载 `x2.xml`；
3. 验证 X2 出生点和地图出发区都是 `(-1.5, -1.5)`；
4. 保留官方机器人网格和控制配置；
5. 把 MuJoCo 日志改到 `~/x2_ws/sim_runtime/log/simulator`。

已有配置不会被覆盖。确实需要重新生成时执行：

```bash
python3 ./prepare_sim_runtime.py --refresh
```

旧配置会先备份为：

```text
~/x2_ws/sim_runtime/configuration.backup-日期时间
```

## 4. 使用 tmux 启动

先创建会话：

```bash
tmux new -s raicom
```

### 窗口 0：MuJoCo

```bash
cd ~/x2_ws/link_u_os_competition-main/Raicom2026/user_control
./start_sim.sh
```

首次运行时选择：

```text
lx2501_3_t2d5
```

### 窗口 1：MC

按 `Ctrl+B`，再按 `C` 新建窗口：

```bash
cd ~/x2_ws/link_u_os_competition-main/Raicom2026/user_control
./start_mc.sh
```

首次运行时同样选择 `lx2501_3_t2d5`。MC 日志会写入：

```text
~/x2_ws/sim_runtime/log/mc
```

### 窗口 2：控制测试

再新建一个窗口：

```bash
cd ~/x2_ws/link_u_os_competition-main/Raicom2026/user_control
source ./env.sh

ros2 service list | grep aimdk
ros2 topic list | grep aima
```

能看到 MC 服务和运动话题后执行：

```bash
./run_first_test.sh
```

脚本会先等待三个必要的 MC 服务，最长等待 10 秒；服务不可见时不会发送
任何控制命令。

脚本会按以下顺序运行：

```text
官方 get_mode.py
→ 官方 set_mode.py JD
→ 官方 set_mode.py SD
→ 等待人工点击 MuJoCo Reset
→ 官方 set_mode.py LD
→ 等待人工确认
→ 0.10 m/s 前进 1 秒
→ 连续发送零速度 1 秒
→ 返回 SD
→ 官方 get_mode.py
```

## 5. 为什么不直接运行官方 localmotion.py

原文件默认以 `0.5 m/s` 前进 `5 秒`，结束时没有显式连续发送零速度。
第一次验证使用 `safe_forward.py`：

- 必须传入 `--simulation` 才能执行；
- 默认速度 `0.10 m/s`；
- 默认时间 `1 秒`；
- 速度上限锁定为 `0.20 m/s`；
- 时间上限锁定为 `3 秒`；
- 正常结束、异常和 `Ctrl+C` 都会连续发送零速度。

不要把本测试脚本用于真机。

## 6. ROS 2 编译目录

当前首次仿真控制使用已经构建好的 `aimdk_msgs`，一般不需要重新编译
`x2_competition_ws`。后续需要构建 ROS 2 包时执行：

```bash
cd ~/x2_ws/link_u_os_competition-main/Raicom2026/user_control
./build_ros2_runtime.sh
```

它会把所有构建产物定向到：

```text
~/x2_ws/ros2_runtime/build
~/x2_ws/ros2_runtime/install
~/x2_ws/ros2_runtime/log
```

不会在家目录或源码目录生成 `build/install/log`。

## 7. 常见检查

检查所有终端的 ROS 2 通信参数：

```bash
echo "$ROS_DOMAIN_ID"
echo "$RMW_IMPLEMENTATION"
echo "$ROS_LOCALHOST_ONLY"
```

仿真参考值：

```text
20
rmw_cyclonedds_cpp
0
```

如确实需要使用其他 Domain ID，请在所有仿真终端执行：

```bash
export RAICOM_ROS_DOMAIN_ID=<实际ID>
source ./env.sh
```

检查生成配置：

```bash
cat ~/x2_ws/sim_runtime/runtime-info.json
```

检查日志：

```bash
find ~/x2_ws/sim_runtime/log -maxdepth 2 -type f
```
