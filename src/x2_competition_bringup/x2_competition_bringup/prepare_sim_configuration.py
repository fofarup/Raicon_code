#!/usr/bin/env python3

import argparse
import os
import shutil
from pathlib import Path

try:
    from ament_index_python.packages import get_package_share_directory
except ImportError:
    get_package_share_directory = None


PACKAGE_NAME = "x2_competition_bringup"


def default_base_config():
    sim_root = os.environ.get("SIM_MUJOCO_DIR")
    if not sim_root:
        return None
    return Path(sim_root).expanduser() / "configuration"


def package_share_directory():
    if get_package_share_directory is not None:
        return Path(get_package_share_directory(PACKAGE_NAME))

    # Allow direct execution from a source checkout before the ROS package is
    # built. The installed console entry point still uses the ament index.
    return Path(__file__).resolve().parents[1]


def parse_arguments(args=None):
    parser = argparse.ArgumentParser(
        description=(
            "Copy an existing sim_mujoco configuration and overlay the "
            "Raicom 2026 competition scene without modifying the SDK."
        )
    )
    parser.add_argument(
        "--base-config",
        type=Path,
        default=default_base_config(),
        help=(
            "Path to sim_mujoco/configuration. It can also be provided "
            "through SIM_MUJOCO_DIR."
        ),
    )
    parser.add_argument(
        "--output",
        type=Path,
        required=True,
        help="New configuration directory. It must not already exist.",
    )
    return parser.parse_args(args)


def main(args=None):
    options = parse_arguments(args)

    if options.base_config is None:
        raise SystemExit(
            "Missing --base-config and SIM_MUJOCO_DIR is not set."
        )

    base_config = options.base_config.expanduser().resolve()
    output = options.output.expanduser().resolve()
    package_share = package_share_directory()
    overlay = package_share / "mujoco_overlay"

    if not (base_config / "robot").is_dir():
        raise SystemExit(
            f"Invalid sim_mujoco configuration: {base_config} "
            "(missing robot directory)"
        )

    if not (overlay / "robot").is_dir():
        raise SystemExit(
            f"Competition overlay is incomplete: {overlay} "
            "(missing robot directory)"
        )

    if output.exists():
        raise SystemExit(
            f"Output already exists: {output}\n"
            "Choose a new output path so existing simulator files are not overwritten."
        )

    output.parent.mkdir(parents=True, exist_ok=True)
    shutil.copytree(base_config, output)
    shutil.copytree(overlay, output, dirs_exist_ok=True)

    scene = (
        output
        / "robot"
        / "lx2501_3_t2d5"
        / "model_info"
        / "scene.xml"
    )
    if not scene.is_file():
        raise SystemExit(
            f"Generated configuration is missing the scene file: {scene}"
        )

    print("Competition simulator configuration created.")
    print(f"Base:   {base_config}")
    print(f"Output: {output}")
    print()
    print("Start MuJoCo with:")
    print(f'  "$SIM_MUJOCO_DIR/bin/start_sim.sh" -c "{output}"')


if __name__ == "__main__":
    main()
