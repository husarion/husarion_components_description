# Copyright 2025 Husarion sp. z o.o.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import os

from ament_index_python import get_package_share_directory
from launch_ros.actions import Node
from nav2_common.launch import ReplaceString

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import (
    EnvironmentVariable,
    LaunchConfiguration,
)


def generate_launch_description():
    husarion_components_description = get_package_share_directory(
        "husarion_components_description"
    )
    gz_bridge_config_path = os.path.join(
        husarion_components_description, "config", "gz_luxonis_depthai_remappings.yaml"
    )

    gz_stereo_bridge_config_path = os.path.join(
        husarion_components_description, "config", "gz_luxonis_depthai_stereo_remappings.yaml"
    )

    robot_namespace = LaunchConfiguration("robot_namespace")
    stereo = LaunchConfiguration("stereo")
    component_name = LaunchConfiguration("component_name")
    gz_bridge_name = LaunchConfiguration("gz_bridge_name")

    namespaced_gz_bridge_config_path = ReplaceString(
        source_file=gz_bridge_config_path,
        replacements={
            "<robot_namespace>": robot_namespace,
            "<component_name>": component_name,
        },
    )

    namespaced_gz_stereo_bridge_config_path = ReplaceString(
        source_file=gz_stereo_bridge_config_path,
        replacements={
            "<robot_namespace>": robot_namespace,
            "<component_name>": component_name,
        },
    )

    declare_component_name = DeclareLaunchArgument(
        "component_name",
        default_value="oak",
        description="Sensor namespace that will appear before all non absolute topics and TF frames, used for distinguishing multiple cameras on the same robot.",
    )

    declare_robot_namespace = DeclareLaunchArgument(
        "robot_namespace",
        default_value=EnvironmentVariable("ROBOT_NAMESPACE", default_value=""),
        description="Namespace which will appear in front of all topics.",
    )

    declare_gz_bridge_name = DeclareLaunchArgument(
        "gz_bridge_name",
        default_value="gz_bridge",
        description="Name of gz bridge node.",
    )

    declare_stereo = DeclareLaunchArgument(
        "stereo",
        default_value="True",
        description="Whether the camera has a stereo pair (OAK-1 models have not).",
        choices=["True", "False"],
    )

    gz_bridge = Node(
        package="ros_gz_bridge",
        executable="parameter_bridge",
        name=gz_bridge_name,
        parameters=[{"config_file": namespaced_gz_bridge_config_path}],
        namespace=robot_namespace,
        output="screen",
    )

    gz_stereo_bridge = Node(
        package="ros_gz_bridge",
        executable="parameter_bridge",
        name=[gz_bridge_name, "_stereo"],
        parameters=[{"config_file": namespaced_gz_stereo_bridge_config_path}],
        namespace=robot_namespace,
        output="screen",
        condition=IfCondition(stereo),
    )

    # gz stamps its depth point cloud with the optical frame but fills it x-forward, so the
    # cloud is computed from the depth image instead, as the real driver does.
    depth_to_points = Node(
        package="depth_image_proc",
        executable="point_cloud_xyz_node",
        name=[gz_bridge_name, "_points"],
        remappings=[
            ("image_rect", [robot_namespace, component_name, "/stereo/image_raw"]),
            ("camera_info", [robot_namespace, component_name, "/stereo/camera_info"]),
            ("points", [robot_namespace, component_name, "/points"]),
        ],
        namespace=robot_namespace,
        output="screen",
        condition=IfCondition(stereo),
    )

    return LaunchDescription(
        [
            declare_component_name,
            declare_robot_namespace,
            declare_gz_bridge_name,
            declare_stereo,
            gz_bridge,
            gz_stereo_bridge,
            depth_to_points,
        ]
    )
