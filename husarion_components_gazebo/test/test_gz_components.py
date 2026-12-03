# Copyright 2024 Husarion S.A.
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

import importlib.util
import os
import re
import sys

import yaml
from ament_index_python.packages import get_package_share_directory

husarion_components_description = get_package_share_directory("husarion_components_description")
husarion_components_gazebo = get_package_share_directory("husarion_components_gazebo")

# Reuse the xacro rendering helpers of husarion_components_description's tests.
sys.path.insert(0, os.path.join(husarion_components_description, "test"))
from test_components_xacro import (  # noqa: E402
    _render_single,
    components_types_with_names,
)


def _aliases():
    path = os.path.join(husarion_components_description, "config/component_aliases.yaml")
    with open(path, encoding="utf-8") as file:
        return yaml.safe_load(file)["aliases"]


def test_gz_sensor_topics_are_bridged(tmpdir_factory):
    """Every gz sensor topic of a bridged component is present in its gz bridge configs
    (config/gz_<launch>_remappings.yaml and, for depthai stereo cameras,
    gz_<launch>_stereo_remappings.yaml), directly or as the `<topic>/points` cloud."""
    launch_module = _gz_components_module()
    for type_name in components_types_with_names:
        _, launch_name, _ = launch_module.resolve_gz_bridge(type_name, _aliases())
        if launch_name is None:
            continue
        bridge_config_paths = [
            os.path.join(husarion_components_gazebo, f"config/gz_{launch_name}{suffix}")
            for suffix in ("_remappings.yaml", "_stereo_remappings.yaml")
        ]
        bridge_config_paths = [path for path in bridge_config_paths if os.path.isfile(path)]
        if not bridge_config_paths:
            continue

        bridged_topics = set()
        for bridge_config_path in bridge_config_paths:
            with open(bridge_config_path, encoding="utf-8") as file:
                bridge_config = file.read()
            bridge_config = bridge_config.replace("<robot_namespace>", "").replace(
                "<component_name>", "/front"
            )
            for entry in yaml.safe_load(bridge_config):
                for key in ("topic_name", "gz_topic_name"):
                    if key in entry:
                        bridged_topics.add(entry[key].lstrip("/"))

        urdf = _render_single(tmpdir_factory, type_name)
        for sensor in urdf.getElementsByTagName("sensor"):
            topic = sensor.getElementsByTagName("topic")[0].firstChild.data.lstrip("/")
            assert (
                topic in bridged_topics or topic + "/points" in bridged_topics
            ), f"{type_name}: gz topic {topic} is not bridged in {bridge_config_paths}"


def _dispatcher_types():
    """Canonical type names handled by urdf/components.urdf.xacro."""
    path = os.path.join(husarion_components_description, "urdf/components.urdf.xacro")
    with open(path, encoding="utf-8") as file:
        dispatcher = file.read()
    model_dicts = re.findall(
        r'name="\w+_models_dict"\s+value="\$\{dict \(\[(.*?)\]\)\}"', dispatcher, re.S
    )
    types = {key for block in model_dicts for key in re.findall(r"\('(\w+)', '[\w-]+'\)", block)}
    types |= set(re.findall(r"type == '(\w+)'", dispatcher)) - {"custom"}
    return types


# Rendering Kinova needs kortex_description (simulation only, not on Lyrical).
NOT_RENDERED_TYPES = {
    "kinova_gen3_6dof",
    "kinova_gen3_6dof_vision",
    "kinova_gen3_7dof",
    "kinova_gen3_7dof_vision",
}


def test_component_types_match_dispatcher(tmpdir_factory):
    """component_aliases.yaml, the launch's type lists and the xacro dispatcher describe
    the same components (the Wibotic station, WCH02, is a world object, not in the URDF)."""
    launch_module = _gz_components_module()
    listed = (set(launch_module.GZ_LAUNCH_NAMES) - {"WCH02"}) | set(
        launch_module.TYPES_WITHOUT_GZ_BRIDGE
    )
    dispatched = _dispatcher_types()

    assert set(_aliases().values()) <= listed, (
        "aliases point to types unknown to gz_components.launch.py: "
        f"{sorted(set(_aliases().values()) - listed)}"
    )
    assert dispatched <= listed, (
        "types handled by components.urdf.xacro unknown to gz_components.launch.py: "
        f"{sorted(dispatched - listed)}"
    )
    assert listed - NOT_RENDERED_TYPES <= dispatched, (
        "types in gz_components.launch.py not handled by components.urdf.xacro: "
        f"{sorted(listed - NOT_RENDERED_TYPES - dispatched)}"
    )

    extra = {"rack": {"elements": [{"length": 0.2, "xyz": "0 0 0", "rpy": "0 0 0"}]}}
    for type_name in sorted(listed - NOT_RENDERED_TYPES):
        urdf = _render_single(tmpdir_factory, type_name, extra=extra.get(type_name))
        assert len(urdf.getElementsByTagName("link")) > 1, f"{type_name} adds no links"


def test_gz_bridge_for_names_and_aliases():
    """Codes, canonical names and short aliases start the same gz bridge."""
    launch_module = _gz_components_module()
    aliases = _aliases()
    for alias, canonical_name in aliases.items():
        assert launch_module.resolve_gz_bridge(alias, aliases) == (
            launch_module.resolve_gz_bridge(canonical_name, aliases)
        ), f"{alias} and {canonical_name} resolve differently"

    expected = {
        "CAM11": "luxonis_depthai",
        "oak_d_pro": "luxonis_depthai",
        "oak": "luxonis_depthai",
        "realsense": "intel_realsense_d435",
        "ouster_os2_64": "ouster_os",
        "rplidar_c1": "slamtec_rplidar",
        "WCH02": "wibotic_station",
        "rack": None,
    }
    for type_name, gz_bridge in expected.items():
        assert launch_module.resolve_gz_bridge(type_name, aliases)[1] == gz_bridge


class _WarningLogger:
    def __init__(self):
        self.messages = []

    def warning(self, message):
        self.messages.append(message)


def test_unknown_component_type_warns():
    """An unknown type only logs a warning - the simulation keeps starting."""
    launch_module = _gz_components_module()
    launch_module.logger = _WarningLogger()
    config = {
        "components": [
            {"type": "rack", "parent_link": "cover_link"},
            {"type": "LDR22,", "parent_link": "cover_link"},
        ]
    }
    actions = launch_module.get_launch_descriptions_from_yaml_node(
        config, husarion_components_gazebo, ""
    )
    assert actions == []
    assert len(launch_module.logger.messages) == 1
    assert "unknown component type 'LDR22,' (components[1])" in launch_module.logger.messages[0]


def test_spawners_do_not_use_the_namespace_flag():
    # spawner --namespace is deprecated in Jazzy and removed in Lyrical.
    launch_dir = os.path.join(get_package_share_directory("husarion_components_gazebo"), "launch")
    for name in os.listdir(launch_dir):
        if not name.endswith(".py"):  # e.g. __pycache__ after importing gz_components
            continue
        with open(os.path.join(launch_dir, name), encoding="utf-8") as file:
            assert '"--namespace"' not in file.read(), name


def _gz_components_module():
    path = os.path.join(husarion_components_gazebo, "launch", "gz_components.launch.py")
    spec = importlib.util.spec_from_file_location("gz_components", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_gz_bridges_start_for_names_aliases_and_codes():
    module = _gz_components_module()
    for types in (["rplidar_s3", "LDR06"], ["oak_d_pro", "oak", "CAM11"], ["zed_m", "CAM05"]):
        for type_name in types:
            actions = module.get_launch_descriptions_from_yaml_node(
                {"components": [{"type": type_name, "parent_link": "cover_link"}]},
                husarion_components_gazebo,
                "",
            )
            assert len(actions) == 1, type_name


def test_every_aliased_type_is_known_to_the_launch():
    # An alias whose canonical type the URDF draws but gz_components does not bridge is
    # only fine for passive parts (frames, mounts, grippers without sensors).
    with open(os.path.join(husarion_components_description, "config/component_aliases.yaml")) as f:
        canonical = set(yaml.safe_load(f)["aliases"].values())
    module = _gz_components_module()
    bridged = []
    for type_name in sorted(canonical):
        actions = module.get_launch_descriptions_from_yaml_node(
            {"components": [{"type": type_name, "parent_link": "cover_link"}]},
            husarion_components_gazebo,
            "",
        )
        if actions:
            bridged.append(type_name)
    for sensor in (
        "orbbec_astra",
        "realsense_d435",
        "zed_2",
        "oak_d_pro_poe",
        "rplidar_s1",
        "ouster_os2_128",
        "velodyne_puck",
        "teltonika",
    ):
        assert sensor in bridged, sensor
