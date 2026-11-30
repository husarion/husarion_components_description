# Copyright 2024 Husarion sp. z o.o.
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

import yaml
from ament_index_python.packages import get_package_share_directory
from launch_ros.actions import SetParameter

from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    IncludeLaunchDescription,
    OpaqueFunction,
)
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import EnvironmentVariable, LaunchConfiguration


def get_value(node: yaml.Node, key: str):
    try:
        return node[key]

    except KeyError:
        return ""


def get_launch_description(
    name: str, package: str, namespace: str, component: yaml.Node, extra_args: dict
):
    component_name = get_value(component, "name")
    robot_namespace = namespace

    # choose a default name
    # these are also defined in husarion_components_description/urdf/*.xacro files
    default_component_names = {
        "camera_box": "camera",
        "intel_realsense_d435": "camera",
        "kinova_6dof": "kinova",
        "kinova_7dof": "kinova",
        "luxonis_depthai": "oak",
        "orbbec_astra": "camera",
        # "ouster_os": "ouster",
        # ^ removed for compatibility with hw driver
        "robotiq": "robotiq",
        # "slamtec_rplidar": "rplidar",
        # ^ removed for compatibility with hw driver
        "stereolabs_zed": "zed",
        "teltonika": "gps",
        "ur": "ur",
        # "velodyne": "velodyne",
        # ^ removed for compatibility with hw driver
        "wibotic_station": "wibotic_station",
    }
    if component_name == "" and name in default_component_names:
        component_name = default_component_names[name]

    gz_bridge_name_prefix = component["type"] + "_gz_bridge"
    component_name_gz_prefix = component_name
    if component_name_gz_prefix != "":
        gz_bridge_name_prefix = component_name_gz_prefix + "_" + gz_bridge_name_prefix

    gz_bridge_name_prefix = gz_bridge_name_prefix.replace("/", "_")

    if "ur" not in name and "kinova" not in name and "robotiq" not in name:
        if len(robot_namespace) and robot_namespace[0] != "/":
            robot_namespace = "/" + robot_namespace
        if len(component_name) and component_name[0] != "/":
            component_name = "/" + component_name

    return IncludeLaunchDescription(
        PythonLaunchDescriptionSource([package, "/launch/gz_", name, ".launch.py"]),
        launch_arguments={
            "robot_namespace": robot_namespace,
            "component_name": component_name,
            "gz_bridge_name": gz_bridge_name_prefix,
            **extra_args,
        }.items(),
    )


def get_launch_descriptions_from_yaml_node(
    node: yaml.Node, package: os.PathLike, namespace: str
) -> IncludeLaunchDescription:
    with open(os.path.join(package, "config", "component_aliases.yaml")) as file:
        aliases = yaml.safe_load(file)["aliases"]

    # Canonical component type -> gz_<name>.launch.py that bridges its sensors.
    gz_launch_names = {
        "teltonika": "teltonika",
        "camera_box": "camera_box",
        "orbbec_astra": "orbbec_astra",
        "realsense_d435": "intel_realsense_d435",
        "zed_2": "stereolabs_zed",
        "zed_2i": "stereolabs_zed",
        "zed_m": "stereolabs_zed",
        "zed_x": "stereolabs_zed",
        "oak_d_pro": "luxonis_depthai",
        "oak_d_pro_poe": "luxonis_depthai",
        "oak_d_lite": "luxonis_depthai",
        "oak_1": "luxonis_depthai",
        "oak_1_lite": "luxonis_depthai",
        "rplidar_s1": "slamtec_rplidar",
        "rplidar_s2": "slamtec_rplidar",
        "rplidar_a2m12": "slamtec_rplidar",
        "rplidar_a3": "slamtec_rplidar",
        "rplidar_c1": "slamtec_rplidar",
        "rplidar_s3": "slamtec_rplidar",
        "ouster_os0_32": "ouster_os",
        "ouster_os0_64": "ouster_os",
        "ouster_os0_128": "ouster_os",
        "ouster_os1_32": "ouster_os",
        "ouster_os1_64": "ouster_os",
        "ouster_os1_128": "ouster_os",
        "ouster_os2_32": "ouster_os",
        "ouster_os2_64": "ouster_os",
        "ouster_os2_128": "ouster_os",
        "velodyne_puck": "velodyne",
        "velodyne_alpha_prime": "velodyne",
        "ur3e": "ur",
        "ur5e": "ur",
        # "kinova_lite": sim_isaac error
        "kinova_gen3_6dof": "kinova_6dof",
        "kinova_gen3_6dof_vision": "kinova_6dof",
        "kinova_gen3_7dof": "kinova_7dof",
        "kinova_gen3_7dof_vision": "kinova_7dof",
        "robotiq_2f_85": "robotiq",
        # GRP03 waiting for release
        # https://github.com/PickNikRobotics/ros2_robotiq_gripper/blob/main/robotiq_description/urdf/robotiq_2f_85_macro.urdf.xacro
        "WCH02": "wibotic_station",
    }

    mono_cameras = ["oak_1", "oak_1_lite"]

    actions = []
    for component in node["components"]:
        component_type = aliases.get(component["type"], component["type"])
        if component_type in gz_launch_names:
            extra_args = {}
            if gz_launch_names[component_type] == "luxonis_depthai":
                extra_args["stereo"] = str(component_type not in mono_cameras)
            if gz_launch_names[component_type] in ("kinova_6dof", "kinova_7dof"):
                extra_args["vision"] = str(component_type.endswith("_vision"))
            actions.append(
                get_launch_description(
                    gz_launch_names[component_type], package, namespace, component, extra_args
                )
            )

    return actions


def launch_setup(context, *args, **kwargs):
    husarion_components_description = get_package_share_directory(
        "husarion_components_description"
    )

    components_config_path = LaunchConfiguration("components_config_path").perform(context)
    namespace = LaunchConfiguration("namespace").perform(context)

    components_config = None
    if components_config_path == "":
        return []

    with open(os.path.join(components_config_path)) as file:
        components_config = yaml.safe_load(file)

    actions = []
    if components_config is not None:
        actions += get_launch_descriptions_from_yaml_node(
            components_config, husarion_components_description, namespace
        )

    return actions


def generate_launch_description():
    declare_components_config_path_arg = DeclareLaunchArgument(
        "components_config_path",
        default_value="",
        description=(
            "Additional components configuration file. Components described in this file "
            "are dynamically included in Panther's urdf."
            "Panther options are described here "
            "https://husarion.com/manuals/panther/panther-options/"
        ),
    )

    declare_namespace_arg = DeclareLaunchArgument(
        "namespace",
        default_value=EnvironmentVariable("ROBOT_NAMESPACE", default_value=""),
        description="Add namespace to all launched nodes",
    )

    actions = [
        declare_components_config_path_arg,
        declare_namespace_arg,
        SetParameter(name="use_sim_time", value=True),
        OpaqueFunction(function=launch_setup),
    ]

    return LaunchDescription(actions)
