#!/usr/bin/env python3

"""Prepare an isolated Raicom MuJoCo runtime without editing vendor files."""

import argparse
import json
import re
import shutil
from datetime import datetime
from pathlib import Path
import xml.etree.ElementTree as ET


ROBOT_NAME = "lx2501_3_t2d5"


def default_x2_root() -> Path:
    return Path.home() / "x2_ws"


def parse_args() -> argparse.Namespace:
    x2_root = default_x2_root()
    parser = argparse.ArgumentParser(
        description="复制官方仿真配置、验证 X2 与比赛地图，并重定向仿真日志。"
    )
    parser.add_argument(
        "--source",
        type=Path,
        default=(
            x2_root
            / "link_u_os_competition-main"
            / "Raicom2026"
            / "sim_mujoco"
            / "configuration"
        ),
        help="官方 sim_mujoco/configuration 目录",
    )
    parser.add_argument(
        "--runtime",
        type=Path,
        default=x2_root / "sim_runtime",
        help="独立仿真运行目录",
    )
    parser.add_argument(
        "--refresh",
        action="store_true",
        help="备份已有 configuration 后重新生成",
    )
    return parser.parse_args()


def vector(element: ET.Element, attribute: str) -> tuple[float, ...]:
    value = element.get(attribute)
    if not value:
        raise RuntimeError(f"{element.tag} 缺少必需属性 {attribute}")
    return tuple(float(item) for item in value.split())


def verify_model_and_map(configuration: Path) -> dict:
    model_info = configuration / "robot" / ROBOT_NAME / "model_info"
    scene_file = model_info / "scene.xml"
    robot_file = model_info / "x2.xml"
    meshes_dir = model_info.parent / "meshes"
    room_file = model_info / "scene" / "room" / "room.xml"

    for required in (scene_file, robot_file, room_file):
        if not required.is_file():
            raise RuntimeError(f"缺少文件：{required}")
    if not meshes_dir.is_dir():
        raise RuntimeError(f"缺少机器人网格目录：{meshes_dir}")

    scene_root = ET.parse(scene_file).getroot()
    included_files = {
        item.get("file") for item in scene_root.findall("include")
    }
    if "x2.xml" not in included_files:
        raise RuntimeError("scene.xml 没有通过 <include> 加载 x2.xml")

    robot_root = ET.parse(robot_file).getroot()
    pelvis = robot_root.find(".//body[@name='pelvis']")
    if pelvis is None:
        raise RuntimeError("x2.xml 中未找到 pelvis 根节点")
    spawn_position = vector(pelvis, "pos")
    spawn_euler = vector(pelvis, "euler")

    room_root = ET.parse(room_file).getroot()
    start = room_root.find(".//geom[@name='start_text']")
    if start is None:
        raise RuntimeError("room.xml 中未找到 start_text 出发区")
    start_position = vector(start, "pos")

    if spawn_position[:2] != start_position[:2]:
        raise RuntimeError(
            "机器人出生点与比赛出发区不一致："
            f"{spawn_position[:2]} != {start_position[:2]}"
        )

    return {
        "robot": ROBOT_NAME,
        "scene": str(scene_file),
        "spawn_position": spawn_position,
        "spawn_euler": spawn_euler,
        "start_position": start_position,
    }


def redirect_simulator_log(configuration: Path, log_dir: Path) -> Path:
    simulator_config = (
        configuration
        / "robot"
        / ROBOT_NAME
        / "simulator"
        / "default.yaml"
    )
    if not simulator_config.is_file():
        raise RuntimeError(f"缺少仿真配置：{simulator_config}")

    original = simulator_config.read_text(encoding="utf-8")
    pattern = re.compile(
        r"^(\s*path:\s*)\./log(\s*(?:#.*)?)$",
        flags=re.MULTILINE,
    )
    replacement_path = log_dir.resolve().as_posix()
    updated, count = pattern.subn(
        lambda match: (
            f"{match.group(1)}{replacement_path}{match.group(2)}"
        ),
        original,
    )
    if count != 1:
        raise RuntimeError(
            "没有唯一找到官方日志配置“path: ./log”；"
            f"实际匹配 {count} 处。"
        )
    simulator_config.write_text(updated, encoding="utf-8")
    return simulator_config


def main() -> None:
    args = parse_args()
    source = args.source.expanduser().resolve()
    runtime = args.runtime.expanduser().resolve()
    configuration = runtime / "configuration"
    simulator_log = runtime / "log" / "simulator"
    mc_log = runtime / "log" / "mc"

    if not (source / "robot").is_dir():
        raise SystemExit(f"无效的官方配置目录：{source}")

    runtime.mkdir(parents=True, exist_ok=True)
    simulator_log.mkdir(parents=True, exist_ok=True)
    mc_log.mkdir(parents=True, exist_ok=True)

    if configuration.exists():
        if not args.refresh:
            raise SystemExit(
                f"运行配置已经存在：{configuration}\n"
                "如需重新生成，请使用 --refresh；旧配置会先被备份。"
            )
        timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
        backup = runtime / f"configuration.backup-{timestamp}"
        shutil.move(str(configuration), str(backup))
        print(f"已有配置已备份到：{backup}")

    shutil.copytree(source, configuration)
    simulator_config = redirect_simulator_log(
        configuration, simulator_log
    )
    verification = verify_model_and_map(configuration)

    marker = runtime / "runtime-info.json"
    marker.write_text(
        json.dumps(
            {
                "source": str(source),
                "configuration": str(configuration),
                "simulator_log": str(simulator_log),
                "mc_log": str(mc_log),
                **verification,
            },
            ensure_ascii=False,
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )

    print("仿真运行目录准备完成。")
    print(f"配置：{configuration}")
    print(f"MuJoCo 日志：{simulator_log}")
    print(f"MC 日志：{mc_log}")
    print(f"已更新：{simulator_config}")
    print(
        "X2 出生位置："
        f"{verification['spawn_position']}，"
        f"出发区：{verification['start_position']}"
    )


if __name__ == "__main__":
    main()
