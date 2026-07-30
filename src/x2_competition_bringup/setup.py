import os
from setuptools import find_packages, setup


package_name = "x2_competition_bringup"


def install_tree(source_directory):
    """Return setuptools data_files entries for a complete directory tree."""
    entries = []
    for root, _, files in os.walk(source_directory):
        if not files:
            continue
        destination = os.path.join("share", package_name, root)
        entries.append(
            (destination, [os.path.join(root, filename) for filename in files])
        )
    return entries


data_files = [
    ("share/ament_index/resource_index/packages", [f"resource/{package_name}"]),
    (f"share/{package_name}", ["package.xml", "LICENSE", "NOTICE"]),
]

for directory in ("config", "docs", "launch", "mujoco_overlay"):
    data_files.extend(install_tree(directory))


setup(
    name=package_name,
    version="0.1.0",
    packages=find_packages(exclude=["test"]),
    data_files=data_files,
    install_requires=["setuptools"],
    zip_safe=True,
    maintainer="fofarup",
    maintainer_email="178082988+fofarup@users.noreply.github.com",
    description="Raicom 2026 X2 competition scene and bringup helpers.",
    license="MulanPSL-2.0",
    entry_points={
        "console_scripts": [
            "prepare_sim_configuration = "
            "x2_competition_bringup.prepare_sim_configuration:main",
            "waypoint_markers = x2_competition_bringup.waypoint_markers:main",
        ],
    },
)

