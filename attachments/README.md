# 比赛地图附件

实际地图附件位于：

```text
src/x2_competition_bringup/mujoco_overlay/
```

包含：

- MuJoCo `scene.xml`
- 场地 `room.xml`
- START、I1、I2、WORK 和标志牌贴图
- 桌子、椅子和杯子模型

这些文件来自用户提供的 `link_u_os_competition-main.tar.gz`，原项目采用
Mulan PSL v2；仓库根 ROS 包中保留了 `LICENSE` 和 `NOTICE`。

没有上传：

- 536 MB 原始压缩包
- 完整机器人 STL 网格
- `mc`、`sim_mujoco` 预编译二进制
- AimDK 的 build/install/log 目录

运行时需要从赛事群或正式渠道获取基础仿真和 SDK 包，再使用本仓库的覆盖层
生成比赛场景配置。

