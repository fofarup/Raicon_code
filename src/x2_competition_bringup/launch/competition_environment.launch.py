from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    profile = LaunchConfiguration("profile")
    config_file = LaunchConfiguration("config_file")

    return LaunchDescription(
        [
            DeclareLaunchArgument(
                "profile",
                default_value="mujoco",
                description="Waypoint profile: mujoco or real_robot",
            ),
            DeclareLaunchArgument(
                "config_file",
                default_value=PathJoinSubstitution(
                    [
                        FindPackageShare("x2_competition_bringup"),
                        "config",
                        "competition_waypoints.yaml",
                    ]
                ),
                description=(
                    "Waypoint YAML path. The package default is used when "
                    "this argument is omitted."
                ),
            ),
            Node(
                package="x2_competition_bringup",
                executable="waypoint_markers",
                name="competition_waypoint_markers",
                output="screen",
                parameters=[
                    {"profile": profile},
                    {
                        "config_file": config_file,
                    },
                ],
            ),
        ]
    )
