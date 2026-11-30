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

import launch.logging
from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    IncludeLaunchDescription,
    OpaqueFunction,
)
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import EnvironmentVariable, LaunchConfiguration

logger = launch.logging.get_logger("husarion_components_description")


def get_value(node: yaml.Node, key: str):
    try:
        return node[key]

    except KeyError:
        return ""


def get_launch_description(name: str, package: str, namespace: str, component: yaml.Node):
    component_name = get_value(component, "name")
    robot_namespace = namespace

    # choose a default name
    # these are also defined in husarion_components_description/urdf/*.xacro files
    default_component_names = {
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
        }.items(),
    )


def load_component_types(package: os.PathLike) -> dict:
    """Aliases, gz bridges and known types shared with urdf/components.urdf.xacro."""
    with open(os.path.join(package, "config", "component_types.yaml")) as file:
        return yaml.safe_load(file)


def resolve_gz_bridge(component_type, component_types: dict):
    """Return (canonical name, gz bridge or None, known) for a component `type` - a
    canonical name, a code or a short alias."""
    canonical_name = component_types["aliases"].get(component_type, component_type)
    gz_bridge = component_types["gz_bridges"].get(canonical_name)
    known = gz_bridge is not None or canonical_name in component_types["known_types"]
    return canonical_name, gz_bridge, known


def get_launch_descriptions_from_yaml_node(
    node: yaml.Node, package: os.PathLike, namespace: str
) -> IncludeLaunchDescription:
    actions = []
    component_types = load_component_types(package)

    for index, component in enumerate(node["components"]):
        component_type = component["type"]
        _, gz_bridge, known = resolve_gz_bridge(component_type, component_types)
        if gz_bridge is not None:
            launch_description = get_launch_description(gz_bridge, package, namespace, component)
            actions.append(launch_description)
        elif not known:
            logger.warning(
                f"unknown component type '{component_type}' "
                f"(components[{index}]) - no gz bridge started. "
                'See README "Available components".'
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
