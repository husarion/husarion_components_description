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


import math
import os
import re
import xml
import xml.dom
import xml.dom.minidom

import pytest
import xacro
import yaml
from ament_index_python.packages import get_package_share_directory

husarion_components_description = get_package_share_directory("husarion_components_description")
xacro_path = os.path.join(husarion_components_description, "test/component.urdf.xacro")

# Type: [component_name, link_name, sensor_link_name, sensor_name, default_component_name]
components_types_with_names = {
    "DEV01": ["", "dev01_link", "", "", ""],
    "DEV02": ["", "dev02_link", "", "", ""],
    "DEV03": ["", "dev03_link", "", "", ""],
    "DEV04H": ["", "dev04h_link", "", "", ""],
    "DEV04L": ["", "dev04l_link", "", "", ""],
    "DEV05": ["", "dev05_link", "", "", ""],
    "DEV06": ["", "dev06_link", "", "", ""],
    "DEV07": ["", "dev07_link", "", "", ""],
    "DEV07T": ["", "dev07t_link", "", "", ""],
    "DEV09": ["", "dev09_link", "", "", ""],
    "LDR01": ["slamtec_rplidar_s1", "laser", "laser", "rplidar", ""],
    "LDR06": ["slamtec_rplidar_s3", "laser", "laser", "rplidar", ""],
    "LDR10": ["ouster_os0_32", "os_lidar", "os_lidar", "ouster", ""],
    "LDR11": ["ouster_os0_64", "os_lidar", "os_lidar", "ouster", ""],
    "LDR12": ["ouster_os0_128", "os_lidar", "os_lidar", "ouster", ""],
    "LDR13": ["ouster_os1_32", "os_lidar", "os_lidar", "ouster", ""],
    "LDR14": ["ouster_os1_64", "os_lidar", "os_lidar", "ouster", ""],
    "LDR15": ["ouster_os1_128", "os_lidar", "os_lidar", "ouster", ""],
    "LDR16": ["ouster_os2_32", "os_lidar", "os_lidar", "ouster", ""],
    "LDR17": ["ouster_os2_64", "os_lidar", "os_lidar", "ouster", ""],
    "LDR18": ["ouster_os2_128", "os_lidar", "os_lidar", "ouster", ""],
    "LDR40": ["ouster_osdome_64", "os_lidar", "os_lidar", "ouster", ""],
    "LDR41": ["ouster_osdome_128", "os_lidar", "os_lidar", "ouster", ""],
    "LDR20": ["velodyne_puck", "velodyne", "velodyne", "velodyne", ""],
    "LDR22": ["velodyne_alpha_prime", "velodyne", "velodyne", "velodyne", ""],
    "LDR50": ["livox_mid360", "livox_frame", "livox_frame", "livox", ""],
    "CAM01": ["orbbec_astra", "link", "color_frame", "camera_color", "camera"],
    "camera_box": ["front_camera", "link", "link", "color", "camera"],
    "CAM03": ["zed2", "camera_center", "left_camera_frame", "camera_color", "zed"],
    "CAM04": ["zed2i", "camera_center", "left_camera_frame", "camera_color", "zed"],
    "CAM05": ["zedm", "camera_center", "left_camera_frame", "camera_color", "zed"],
    "CAM06": ["zedx", "camera_center", "left_camera_frame", "camera_color", "zed"],
    "CAM07": ["realsense_d555", "link", "color_frame", "intel_realsense_d555_color", "camera"],
    "CAM08": ["oak_d_cm4_poe", "link", "rgb_camera_frame", "color", "oak"],
    "CAM09": ["oak_1_poe", "link", "rgb_camera_frame", "color", "oak"],
    "CAM10": ["oak_d_s2_poe", "link", "rgb_camera_frame", "color", "oak"],
    "CAM11": ["oak_d_pro", "link", "rgb_camera_frame", "color", "oak"],
    "CAM12": ["oak_d_pro_poe", "link", "rgb_camera_frame", "color", "oak"],
    "MAN01": ["ur3e", "base_link", "", "", "ur"],
    "MAN02": ["ur5e", "base_link", "", "", "ur"],
    # "MAN03": ["kinova_lite",               "base_link",    "",         "",""], use_isaac error
    # "MAN04": ["kinova_gen3_6dof", "base_link", "", "", ""],
    # "MAN05": [
    #     "kinova_gen3_6dof",
    #     "base_link",
    #     "camera_color_frame",
    #     "camera_sensor",
    #     "kinova_gen3_6dof",
    # ],
    # "MAN06": ["kinova_gen3_7dof", "base_link", "", "", ""],
    # "MAN07": [
    #     "kinova_gen3_7dof",
    #     "base_link",
    #     "camera_color_frame",
    #     "camera_sensor",
    #     "kinova_gen3_7dof",
    # ],
    # "GRP01": [], not implemented in robotiq_description
    "GRP02": ["robotiq", "robotiq_85_base_link", "", "", "robotiq"],
    # "GRP03": ["robotiq", "robotiq_140_base_link", "", "", ""], not implemented in robotiq_description,
    "WCH01": ["wibotic_receiver", "mount_link", "", "", "wibotic_receiver"],
}


class ComponentsYamlParseUtils:
    __test__ = False

    def __init__(self, components_config_path: str) -> None:
        self.components_config_path = components_config_path
        self._urdf = xml.dom.minidom.Document()

    def save_yaml(self, node: yaml.Node) -> None:
        with open(self.components_config_path, mode="w", encoding="utf-8") as file:
            yaml.dump(node, file, default_flow_style=False)

    def create_component(
        self,
        type: str,
        component_name: str,
        parent_link="cover_link",
        xyz="0.0 0.0 0.0",
        rpy="0.0 0.0 0.0",
    ) -> dict:
        component = {
            "type": type,
            "parent_link": parent_link,
            "xyz": xyz,
            "rpy": rpy,
        }

        if component_name != "":
            component["name"] = component_name

        return component

    def does_urdf_parse(self) -> bool:
        try:
            self._urdf = xacro.process_file(
                xacro_path, mappings={"components_config_path": self.components_config_path}
            )
        except xacro.XacroException as e:
            print(f"XacroException: {e}")
            return False
        return True

    def does_link_exist(self, doc: xml.dom.minidom.Document, link_name: str) -> bool:
        links = doc.getElementsByTagName("link")
        for link in links:
            if link.getAttribute("name") == link_name:
                return True
        return False

    def does_sensor_name_exist(
        self, doc: xml.dom.minidom.Document, link_name: str, sensor_name: str
    ) -> bool:
        gazebos_tags = doc.getElementsByTagName("gazebo")
        for tag in gazebos_tags:
            if tag.getAttribute("reference") == link_name:
                sensors = doc.getElementsByTagName("sensor")
                for sensor in sensors:
                    if sensor.getAttribute("name") == sensor_name:
                        return True

        return False

    def get_sensor_topic(self, sensor_name: str) -> str:
        for sensor in self._urdf.getElementsByTagName("sensor"):
            if sensor.getAttribute("name") != sensor_name:
                continue

            topics = sensor.getElementsByTagName("topic")
            if len(topics) == 1 and topics[0].firstChild is not None:
                return topics[0].firstChild.data

        raise AssertionError(f"Topic for sensor {sensor_name} not found")

    def test_component(self, component: dict, expected_result: list, components_config_path: str):
        names = components_types_with_names[component["type"]]
        component_model_name = names[0]
        link_name = names[1]
        sensor_link_name = names[2]
        sensor_name = names[3]
        default_component_name = names[4]

        namespaced_link_name = link_name
        namespaced_sensor_link_name = sensor_link_name
        namespaced_sensor_name = sensor_name

        component_name = ""
        if "name" in component:
            component_name = component["name"]

        if component_name == "":
            component_name = default_component_name

        if component_name != "":
            namespaced_link_name = component_name + "_" + namespaced_link_name
            namespaced_sensor_link_name = component_name + "_" + namespaced_sensor_link_name
            namespaced_sensor_name = component_name + "_" + namespaced_sensor_name

        if self.does_urdf_parse() != expected_result[0]:
            assert (
                False
            ), f"Expected prase result {expected_result[0]} with file {components_config_path} and component {component_model_name}."

        if self.does_link_exist(self._urdf, namespaced_link_name) != expected_result[1]:
            assert (
                False
            ), f"Link name: {namespaced_link_name}. Expected result {expected_result[1]} with file {components_config_path} and component {component_model_name} for this urdf {self._urdf.toprettyxml()}."

        if (
            names[2] != ""
            and self.does_sensor_name_exist(
                self._urdf, namespaced_sensor_link_name, namespaced_sensor_name
            )
            != expected_result[2]
        ):
            assert (
                False
            ), f"Sensor name: {namespaced_sensor_name}, sensor link name: {namespaced_sensor_link_name}. Expected result {expected_result[2]} with file {components_config_path} and component {component_model_name} for this urdf ."


def test_all_good_single_components(tmpdir_factory):
    for type_name, value in components_types_with_names.items():
        component_name = value[0]
        folder_name = component_name

        if "DEV" in type_name:
            folder_name = type_name

        dir = tmpdir_factory.mktemp(folder_name)
        components_config_path = dir.join(folder_name + "_test_components.yaml")

        utils = ComponentsYamlParseUtils(str(components_config_path))
        components = {
            "components": [
                utils.create_component(type_name, component_name),
                utils.create_component(type_name, ""),
            ],
        }

        utils.save_yaml(components)

        for component in components["components"]:
            utils.test_component(component, [True, True, True], str(components_config_path))


def test_zed_uses_v5_topics(tmpdir_factory):
    components_config_path = tmpdir_factory.mktemp("zed_v5").join("components.yaml")
    utils = ComponentsYamlParseUtils(str(components_config_path))
    utils.save_yaml(
        {
            "components": [
                utils.create_component("CAM03", "front_camera"),
            ],
        }
    )

    assert utils.does_urdf_parse()
    assert (
        utils.get_sensor_topic("front_camera_camera_color")
        == "front_camera/zed_node/rgb/color/rect/image"
    )
    assert (
        utils.get_sensor_topic("front_camera_camera_depth")
        == "front_camera/zed_node/depth/depth_registered"
    )


MESH_URI_PREFIX = "package://husarion_components_description/"


def _render_single(tmpdir_factory, type_name, component_name="front", extra=None):
    config_path = tmpdir_factory.mktemp(type_name).join("config.yaml")
    utils = ComponentsYamlParseUtils(str(config_path))
    component = utils.create_component(type_name, component_name)
    component.update(extra or {})
    utils.save_yaml({"components": [component]})
    assert utils.does_urdf_parse(), f"{type_name} failed to parse"
    return utils._urdf


def test_mesh_files_exist(tmpdir_factory):
    for type_name in components_types_with_names:
        urdf = _render_single(tmpdir_factory, type_name)
        for mesh in urdf.getElementsByTagName("mesh"):
            uri = mesh.getAttribute("filename")
            if not uri.startswith(MESH_URI_PREFIX):
                continue
            path = os.path.join(husarion_components_description, uri.removeprefix(MESH_URI_PREFIX))
            assert os.path.isfile(path), f"{type_name}: mesh {uri} does not exist"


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
            os.path.join(husarion_components_description, f"config/gz_{launch_name}{suffix}")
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
        config, husarion_components_description, ""
    )
    assert actions == []
    assert len(launch_module.logger.messages) == 1
    assert "unknown component type 'LDR22,' (components[1])" in launch_module.logger.messages[0]


def test_urdf_is_valid_launch_parameter(tmpdir_factory):
    """launch_ros parses string parameters as YAML before passing them on, so a
    robot_description that isn't valid YAML (e.g. a comment like "<!-- mass: ... -->"
    copied from a macro into the URDF) stops robot_state_publisher from starting."""
    for type_name in components_types_with_names:
        urdf = _render_single(tmpdir_factory, type_name).toprettyxml(indent="  ")
        try:
            yaml.safe_load(urdf)
        except yaml.YAMLError as error:
            raise AssertionError(
                f"{type_name}: URDF can't be passed as a launch_ros parameter: {error}"
            )


def _rpy_to_matrix(roll, pitch, yaw):
    cr, sr = math.cos(roll), math.sin(roll)
    cp, sp = math.cos(pitch), math.sin(pitch)
    cy, sy = math.cos(yaw), math.sin(yaw)
    return [
        [cy * cp, cy * sp * sr - sy * cr, cy * sp * cr + sy * sr],
        [sy * cp, sy * sp * sr + cy * cr, sy * sp * cr - cy * sr],
        [-sp, cp * sr, cp * cr],
    ]


def _compose(parent, child):
    """Compose (rotation, translation) transforms: parent * child."""
    (r_a, t_a), (r_b, t_b) = parent, child
    rot = [[sum(r_a[i][k] * r_b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
    trans = [sum(r_a[i][k] * t_b[k] for k in range(3)) + t_a[i] for i in range(3)]
    return rot, trans


def _frames_from(urdf, root):
    """Transforms of every link below `root`, relative to `root`."""
    children = {}
    for joint in urdf.getElementsByTagName("joint"):
        parent = joint.getElementsByTagName("parent")[0].getAttribute("link")
        child = joint.getElementsByTagName("child")[0].getAttribute("link")
        xyz, rpy = [0.0] * 3, [0.0] * 3
        origins = joint.getElementsByTagName("origin")
        if origins:
            if origins[0].getAttribute("xyz"):
                xyz = [float(v) for v in origins[0].getAttribute("xyz").split()]
            if origins[0].getAttribute("rpy"):
                rpy = [float(v) for v in origins[0].getAttribute("rpy").split()]
        children.setdefault(parent, []).append((child, (_rpy_to_matrix(*rpy), xyz)))

    identity = ([[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]], [0.0, 0.0, 0.0])
    frames, stack = {root: identity}, [root]
    while stack:
        link = stack.pop()
        for child, transform in children.get(link, []):
            frames[child] = _compose(frames[link], transform)
            stack.append(child)
    return frames


def _render_xacro(tmpdir_factory, folder, content):
    path = tmpdir_factory.mktemp(folder).join("reference.urdf.xacro")
    with open(str(path), mode="w", encoding="utf-8") as file:
        file.write(content)
    return xacro.process_file(str(path))


def _package_version(package):
    """Version of an installed package, read from its package.xml."""
    path = os.path.join(get_package_share_directory(package), "package.xml")
    version = xml.dom.minidom.parse(path).getElementsByTagName("version")[0].firstChild.data
    return tuple(int(part) for part in version.strip().split("."))


def _assert_same_frames(
    type_name, ours, reference, root, ignored=(), overrides=None, reference_package=None
):
    """Our frames must match the manufacturer frames (names and poses relative to `root`).
    `ignored` - links not compared, `overrides` - {link: expected translation} where we
    deliberately differ from the manufacturer description."""
    overrides = overrides or {}
    reference_label = (
        f"{reference_package} {'.'.join(map(str, _package_version(reference_package)))}"
        if reference_package
        else "reference"
    )
    our_frames = {k: v for k, v in _frames_from(ours, root).items() if k not in ignored}
    ref_frames = {k: v for k, v in _frames_from(reference, root).items() if k not in ignored}
    assert set(our_frames) == set(ref_frames), (
        f"{type_name}: frame names differ from the manufacturer description "
        f"({reference_label}) - "
        f"missing: {sorted(set(ref_frames) - set(our_frames))}, "
        f"extra: {sorted(set(our_frames) - set(ref_frames))}"
    )
    for link, (ref_rot, ref_trans) in ref_frames.items():
        our_rot, our_trans = our_frames[link]
        expected = overrides.get(link, ref_trans)
        for i in range(3):
            assert (
                abs(our_trans[i] - expected[i]) < 1e-6
            ), f"{type_name}: {link} position {our_trans} != {expected} ({reference_label})"
            for j in range(3):
                assert (
                    abs(our_rot[i][j] - ref_rot[i][j]) < 1e-6
                ), f"{type_name}: {link} orientation differs from {reference_label}"


def _assert_gz_frames_exist(type_name, urdf):
    links = {link.getAttribute("name") for link in urdf.getElementsByTagName("link")}
    for gazebo in urdf.getElementsByTagName("gazebo"):
        if gazebo.getAttribute("reference"):
            assert (
                gazebo.getAttribute("reference") in links
            ), f"{type_name}: gazebo reference {gazebo.getAttribute('reference')} not in URDF"
    for frame_id in urdf.getElementsByTagName("gz_frame_id"):
        assert (
            frame_id.firstChild.data in links
        ), f"{type_name}: gz_frame_id {frame_id.firstChild.data} not in URDF"


ZED_REFERENCE_XACRO = """<robot name="reference" xmlns:xacro="http://wiki.ros.org/xacro">
  <link name="cover_link" />
  <xacro:include filename="$(find husarion_components_description)/urdf/stereolabs_zed.urdf.xacro"
    ns="camera" />
  <xacro:camera.zed_camera parent_link="cover_link" model="{model}" />
</robot>"""


def test_zed_frames_match_zed_description(tmpdir_factory):
    """Own ZED descriptions (Husarion meshes) keep the frames of zed_description, so the
    zed-ros2-wrapper data lands in the right place. Fails when Stereolabs changes them."""
    # The ZED frames follow zed_description 0.2.0; a distro whose binaries are older (e.g.
    # Lyrical, still at 0.1.5 with a different optical_offset_x) has nothing to compare against.
    version = _package_version("zed_description")
    if version < (0, 2, 0):
        pytest.skip(
            f"installed zed_description {'.'.join(map(str, version))} predates 0.2.0, "
            "which the ZED frames follow"
        )
    for type_name, model in {"zed_2": "zed2", "zed_2i": "zed2i", "zed_x": "zedx"}.items():
        ours = _render_single(tmpdir_factory, type_name, component_name="")
        reference = _render_xacro(
            tmpdir_factory, f"ref_{model}", ZED_REFERENCE_XACRO.format(model=model)
        )
        _assert_same_frames(
            type_name, ours, reference, root="zed_camera_link", reference_package="zed_description"
        )
        _assert_gz_frames_exist(type_name, ours)


OAK_REFERENCE_XACRO = """<robot name="reference" xmlns:xacro="http://wiki.ros.org/xacro">
  <link name="cover_link" />
  <xacro:include filename="$(find husarion_components_description)/urdf/luxonis_depthai.urdf.xacro"
    ns="camera" />
  <xacro:camera.luxonis_depthai parent_link="cover_link" model="{model}" />
</robot>"""

OAK_STEREO_FRAMES = (
    "oak_left_camera_frame",
    "oak_left_camera_optical_frame",
    "oak_right_camera_frame",
    "oak_right_camera_optical_frame",
)


def test_oak_frames_match_depthai_descriptions(tmpdir_factory):
    """Own OAK descriptions (Husarion meshes) keep the frames of depthai_descriptions, so the
    depthai-ros data lands in the right place. Fails when Luxonis changes them.
    The collision box is ours (sized from our meshes), so it isn't compared."""
    cases = {
        # type: (depthai_descriptions model, ignored frames, overridden translations)
        "oak_d_pro": ("OAK-D-PRO", (), {}),
        "oak_d_s2_poe": ("OAK-D-S2-POE", (), {}),
        # OAK-D Pro PoE has the S2 PoE enclosure and frames (board NG9097)
        "oak_d_pro_poe": ("OAK-D-S2-POE", (), {}),
        # depthai_descriptions 2.13 places every stereo pair at +-37.5 mm, but on the
        # CM4 PoE the stereo cameras are 90 mm apart with the RGB camera 13 mm from the
        # right one (luxonis/depthai-boards OAK-D-CM4-POE.json).
        "oak_d_cm4_poe": (
            "OAK-D-CM4-POE",
            (),
            {
                "oak_left_camera_frame": [0.0, 0.077, 0.0],
                "oak_left_camera_optical_frame": [0.0, 0.077, 0.0],
                "oak_right_camera_frame": [0.0, -0.013, 0.0],
                "oak_right_camera_optical_frame": [0.0, -0.013, 0.0],
            },
        ),
        # Not in depthai_descriptions 2.13 - compared with OAK-1 (same single RGB camera).
        # OAK-1 PoE has no stereo pair, so the left/right frames OAK-1 gets are skipped.
        "oak_1_poe": ("OAK-1", OAK_STEREO_FRAMES, {}),
    }
    for type_name, (model, ignored, overrides) in cases.items():
        ours = _render_single(tmpdir_factory, type_name, component_name="")
        reference = _render_xacro(
            tmpdir_factory, f"ref_{type_name}", OAK_REFERENCE_XACRO.format(model=model)
        )
        _assert_same_frames(
            type_name,
            ours,
            reference,
            root="oak_link",
            ignored=("oak_model_collision",) + ignored,
            overrides=overrides,
            reference_package="depthai_descriptions",
        )
        _assert_gz_frames_exist(type_name, ours)


EXAMPLE_XACRO = os.path.join(
    husarion_components_description, "urdf/custom_component_example.urdf.xacro"
)


def _render_custom(tmpdir_factory, folder, entry):
    config_path = tmpdir_factory.mktemp(folder).join("config.yaml")
    with open(str(config_path), mode="w", encoding="utf-8") as file:
        yaml.dump({"components": [entry]}, file)
    utils = ComponentsYamlParseUtils(str(config_path))
    assert utils.does_urdf_parse(), f"custom component failed to parse: {entry}"
    return utils


def test_custom_component_with_package(tmpdir_factory):
    utils = _render_custom(
        tmpdir_factory,
        "custom_pkg",
        {
            "type": "custom",
            "name": "my_sensor",
            "package": "husarion_components_description",
            "file": "urdf/custom_component_example.urdf.xacro",
            "parent_link": "cover_link",
            "xyz": "0.0 0.0 0.1",
            "rpy": "0.0 0.0 0.0",
        },
    )
    assert utils.does_link_exist(utils._urdf, "my_sensor_link")


def test_custom_component_with_absolute_path(tmpdir_factory):
    utils = _render_custom(
        tmpdir_factory,
        "custom_abs",
        {
            "type": "custom",
            "name": "my_sensor",
            "file": EXAMPLE_XACRO,
            "parent_link": "cover_link",
        },
    )
    assert utils.does_link_exist(utils._urdf, "my_sensor_link")


def test_custom_component_with_macro_name_override(tmpdir_factory):
    fixture = tmpdir_factory.mktemp("custom_macro").join("renamed.urdf.xacro")
    with open(str(fixture), mode="w", encoding="utf-8") as file:
        file.write(
            '<robot xmlns:xacro="http://wiki.ros.org/xacro">'
            '<xacro:macro name="my_macro" '
            "params=\"parent_link xyz:='0 0 0' rpy:='0 0 0' "
            "component_name:='' robot_namespace:='' use_tf_prefix:=True component:={}\">"
            '<link name="${component_name}_link"/>'
            '<joint name="${parent_link}_to_${component_name}_joint" type="fixed">'
            '<parent link="${parent_link}"/><child link="${component_name}_link"/>'
            '<origin xyz="${xyz}" rpy="${rpy}"/></joint>'
            "</xacro:macro></robot>"
        )
    utils = _render_custom(
        tmpdir_factory,
        "custom_macro_cfg",
        {
            "type": "custom",
            "name": "renamed",
            "file": str(fixture),
            "macro_name": "my_macro",
            "parent_link": "cover_link",
        },
    )
    assert utils.does_link_exist(utils._urdf, "renamed_link")


def test_custom_component_receives_raw_component_dict(tmpdir_factory):
    """The dispatcher forwards the full yaml entry as `component`, so a custom
    macro can read its own extra keys beyond the standard signature (e.g.
    camera_mount's camera_mount_angle_1/2)."""
    fixture = tmpdir_factory.mktemp("custom_extra").join("extra.urdf.xacro")
    with open(str(fixture), mode="w", encoding="utf-8") as file:
        file.write(
            '<robot xmlns:xacro="http://wiki.ros.org/xacro">'
            '<xacro:macro name="with_extra" '
            "params=\"parent_link xyz:='0 0 0' rpy:='0 0 0' "
            "component_name:='' robot_namespace:='' use_tf_prefix:=True component:={}\">"
            "<link name=\"${component_name}_${component['extra_field']}_link\"/>"
            '<joint name="${parent_link}_to_${component_name}_joint" type="fixed">'
            '<parent link="${parent_link}"/>'
            "<child link=\"${component_name}_${component['extra_field']}_link\"/>"
            '<origin xyz="${xyz}" rpy="${rpy}"/></joint>'
            "</xacro:macro></robot>"
        )
    utils = _render_custom(
        tmpdir_factory,
        "custom_extra_cfg",
        {
            "type": "custom",
            "name": "sensor",
            "file": str(fixture),
            "macro_name": "with_extra",
            "parent_link": "cover_link",
            "extra_field": "hello",
        },
    )
    assert utils.does_link_exist(utils._urdf, "sensor_hello_link")


def _ouster_lidar_joint(tmpdir_factory, type_name):
    dir = tmpdir_factory.mktemp(type_name)
    path = str(dir.join("components.yaml"))
    utils = ComponentsYamlParseUtils(path)
    utils.save_yaml({"components": [utils.create_component(type_name, "")]})
    urdf = xacro.process_file(xacro_path, mappings={"components_config_path": path})
    for joint in urdf.getElementsByTagName("joint"):
        child = joint.getElementsByTagName("child")[0].getAttribute("link")
        if child.endswith("os_lidar"):
            origin = joint.getElementsByTagName("origin")[0]
            xyz = [float(v) for v in origin.getAttribute("xyz").split()]
            rpy = [float(v) for v in origin.getAttribute("rpy").split()]
            return xyz, rpy
    raise AssertionError(f"no os_lidar joint for {type_name}")


def test_ouster_lidar_frame_matches_the_sensor(tmpdir_factory):
    # Ouster's lidar_to_sensor_transform: a 180 deg turn about z and the lidar origin's height,
    # 36.180 mm on OS0/OS1, 78.296 mm on OS2 (Rev7 drawing, OS-2-128 metadata; older OS2 units
    # give 74.296 mm) and 47.824 mm on OSDome. The driver stamps the cloud in os_lidar.
    for type_name, height in (
        ("LDR10", 0.03618),
        ("LDR15", 0.03618),
        ("LDR17", 0.078296),
        ("LDR40", 0.047824),
    ):
        xyz, rpy = _ouster_lidar_joint(tmpdir_factory, type_name)
        assert abs(xyz[2] - height) < 1e-6, (type_name, xyz)
        assert abs(rpy[2] - 3.141592653589793) < 1e-6, (type_name, rpy)


def test_ouster_has_the_driver_frame_tree(tmpdir_factory):
    # ouster-ros publishes os_sensor -> os_lidar and os_sensor -> os_imu; os_sensor sits on
    # <name>_link (the mounting point) and os_imu at the sensor's imu_to_sensor_transform.
    for component_name, prefix in (("", ""), ("front", "front_")):
        config_path = tmpdir_factory.mktemp(f"ouster_tree_{prefix}").join("components.yaml")
        utils = ComponentsYamlParseUtils(str(config_path))
        utils.save_yaml({"components": [utils.create_component("LDR13", component_name)]})
        assert utils.does_urdf_parse()
        frames = _frames_from(utils._urdf, f"{prefix or 'ouster_'}link")

        assert _close(frames[f"{prefix}os_sensor"][1], [0.0, 0.0, 0.0])
        for child in ("os_lidar", "os_imu"):
            joint = _joints_to(utils._urdf, f"{prefix}{child}")
            assert len(joint) == 1, child
            assert (
                joint[0].getElementsByTagName("parent")[0].getAttribute("link")
                == f"{prefix}os_sensor"
            ), child
        assert _close(frames[f"{prefix}os_imu"][1], [0.006253, -0.011775, 0.007645])


def _render_camera_box(tmpdir_factory, folder, entries):
    config_path = tmpdir_factory.mktemp(folder).join("components.yaml")
    utils = ComponentsYamlParseUtils(str(config_path))
    utils.save_yaml({"components": entries})
    assert utils.does_urdf_parse(), f"camera_box failed to parse: {entries}"
    return utils._urdf


def _joints_to(urdf, child_link):
    joints = []
    for joint in urdf.getElementsByTagName("joint"):
        if joint.getElementsByTagName("child")[0].getAttribute("link") == child_link:
            joints.append(joint)
    return joints


def _origin(element):
    origin = element.getElementsByTagName("origin")[0]
    xyz = [float(v) for v in origin.getAttribute("xyz").split()]
    rpy = [float(v) for v in origin.getAttribute("rpy").split()]
    return xyz, rpy


def _box_of(urdf, link_name):
    for link in urdf.getElementsByTagName("link"):
        if link.getAttribute("name") == link_name:
            visual = link.getElementsByTagName("visual")[0]
            size = visual.getElementsByTagName("box")[0].getAttribute("size")
            return [float(v) for v in size.split()], _origin(visual)[0]
    raise AssertionError(f"no link {link_name}")


def _close(a, b):
    return all(abs(x - y) < 1e-6 for x, y in zip(a, b)) and len(a) == len(b)


def test_camera_box_default_name_gives_the_camera_node_frame(tmpdir_factory):
    # The camera node stamps camera_optical_frame by default; the default name must give it,
    # with exactly one parent each, so nothing else may publish it.
    urdf = _render_camera_box(
        tmpdir_factory,
        "camera_box_default",
        [{"type": "camera_box", "parent_link": "cover_link", "xyz": "0.2 0.0 0.05"}],
    )
    body = _joints_to(urdf, "camera_link")
    optical = _joints_to(urdf, "camera_optical_frame")
    assert len(body) == 1 and len(optical) == 1
    assert body[0].getElementsByTagName("parent")[0].getAttribute("link") == "cover_link"
    assert optical[0].getElementsByTagName("parent")[0].getAttribute("link") == "camera_link"
    assert body[0].getAttribute("type") == "fixed" and optical[0].getAttribute("type") == "fixed"
    assert _close(_origin(body[0])[0], [0.2, 0.0, 0.05])
    assert _close(_origin(body[0])[1], [0.0, 0.0, 0.0])


def test_camera_box_named(tmpdir_factory):
    urdf = _render_camera_box(
        tmpdir_factory,
        "camera_box_named",
        [
            {"type": "camera_box", "name": "rear_camera", "parent_link": "cover_link"},
            {"type": "camera_box", "parent_link": "cover_link"},
        ],
    )
    for frame in ("rear_camera_link", "rear_camera_optical_frame", "camera_link"):
        assert len(_joints_to(urdf, frame)) == 1, frame


def test_camera_box_optical_rotation(tmpdir_factory):
    urdf = _render_camera_box(
        tmpdir_factory,
        "camera_box_optical",
        [{"type": "camera_box", "parent_link": "cover_link", "rpy": "0.1 0.2 0.3"}],
    )
    xyz, rpy = _origin(_joints_to(urdf, "camera_optical_frame")[0])
    assert _close(xyz, [0.0, 0.0, 0.0])
    assert _close(rpy, [-math.pi / 2, 0.0, -math.pi / 2])
    assert _close(_origin(_joints_to(urdf, "camera_link")[0])[1], [0.1, 0.2, 0.3])


def test_camera_box_size(tmpdir_factory):
    # The box extends back from the lens: its centre is half the depth behind the origin.
    urdf = _render_camera_box(
        tmpdir_factory,
        "camera_box_size",
        [{"type": "camera_box", "parent_link": "cover_link", "size": "0.05 0.12 0.04"}],
    )
    size, centre = _box_of(urdf, "camera_link")
    assert _close(size, [0.05, 0.12, 0.04])
    assert _close(centre, [-0.025, 0.0, 0.0])


def test_camera_box_default_size(tmpdir_factory):
    urdf = _render_camera_box(
        tmpdir_factory,
        "camera_box_default_size",
        [{"type": "camera_box", "parent_link": "cover_link"}],
    )
    size, centre = _box_of(urdf, "camera_link")
    assert _close(size, [0.03, 0.08, 0.03])
    assert _close(centre, [-0.015, 0.0, 0.0])


def test_oak_d_pro_poe_frames(tmpdir_factory):
    # CAM12 gives the frames depthai stamps, each with one parent: oak_rgb_camera_optical_frame
    # and the stereo pair 75 mm apart (Luxonis' NG9097 datasheet), plus a collision box of the
    # datasheet's 111 x 40 x 31.3 mm.
    config_path = tmpdir_factory.mktemp("oak_d_pro_poe").join("components.yaml")
    utils = ComponentsYamlParseUtils(str(config_path))
    utils.save_yaml({"components": [utils.create_component("CAM12", "", xyz="0.1 0.0 0.05")]})
    assert utils.does_urdf_parse()
    urdf = utils._urdf

    mount = _joints_to(urdf, "oak_mount_link")
    assert len(mount) == 1
    assert mount[0].getElementsByTagName("parent")[0].getAttribute("link") == "cover_link"
    assert _close(_origin(mount[0])[0], [0.1, 0.0, 0.05])
    body = _joints_to(urdf, "oak_link")
    assert len(body) == 1
    assert body[0].getElementsByTagName("parent")[0].getAttribute("link") == "oak_mount_link"

    for side, y in (("rgb", 0.0), ("left", 0.0375), ("right", -0.0375)):
        frame = _joints_to(urdf, f"oak_{side}_camera_frame")
        optical = _joints_to(urdf, f"oak_{side}_camera_optical_frame")
        assert len(frame) == 1 and len(optical) == 1, side
        assert frame[0].getElementsByTagName("parent")[0].getAttribute("link") == "oak_link"
        assert _close(_origin(frame[0])[0], [0.0, y, 0.0]), side
        assert _close(_origin(optical[0])[1], [-math.pi / 2, 0.0, -math.pi / 2]), side

    for link in urdf.getElementsByTagName("link"):
        if link.getAttribute("name") == "oak_model_collision":
            size = link.getElementsByTagName("box")[0].getAttribute("size")
            assert _close([float(v) for v in size.split()], [0.111, 0.040, 0.0313])
            break
    else:
        raise AssertionError("no oak_model_collision link")


def test_oak_xyz_places_the_mount_link(tmpdir_factory):
    # Centre of the M4 holes on the back face, from <name>_link (RGB camera), measured on the
    # Luxonis enclosure STEP files.
    mounts = {
        "oak_d_pro": [-0.0229, 0.0, -0.0048],
        "oak_d_pro_poe": [-0.0314, 0.0, 0.0010],
        "oak_d_s2_poe": [-0.0314, 0.0, 0.0010],
        "oak_d_cm4_poe": [-0.0297, 0.0335, -0.0070],
        "oak_1_poe": [-0.0310, 0.0, 0.0],
        "oak_d_lite": [-0.0149, 0.0, -0.0005],
        "oak_1": [-0.0228, 0.0, -0.0077],
        "oak_1_lite": [-0.0228, 0.0, -0.0077],
    }
    for type_name, mount in mounts.items():
        urdf = _render_single(tmpdir_factory, type_name, component_name="")
        joint = _joints_to(urdf, "oak_mount_link")
        assert len(joint) == 1, type_name
        assert joint[0].getElementsByTagName("parent")[0].getAttribute("link") == "cover_link"
        link_from_mount = _frames_from(urdf, "oak_mount_link")["oak_link"][1]
        assert _close([-v for v in link_from_mount], mount), type_name


def _sensor(urdf, sensor_name):
    for sensor in urdf.getElementsByTagName("sensor"):
        if sensor.getAttribute("name") == sensor_name:
            return sensor
    raise AssertionError(f"no sensor {sensor_name}")


def _text(element, tag):
    return element.getElementsByTagName(tag)[0].firstChild.data


def test_camera_box_gz_sensor_defaults(tmpdir_factory):
    # Same topics and frame as usb_cam / v4l2_camera, so sim and HW need the same config.
    urdf = _render_camera_box(
        tmpdir_factory,
        "camera_box_gz_default",
        [{"type": "camera_box", "parent_link": "cover_link"}],
    )
    sensor = _sensor(urdf, "camera_color")
    assert sensor.getAttribute("type") == "camera"
    assert sensor.parentNode.getAttribute("reference") == "camera_link"
    assert _text(sensor, "topic") == "camera/image_raw"
    assert _text(sensor, "gz_frame_id") == "camera_optical_frame"
    assert float(_text(sensor, "update_rate")) == 30.0
    assert int(_text(sensor, "width")) == 640 and int(_text(sensor, "height")) == 480
    assert abs(float(_text(sensor, "horizontal_fov")) - math.radians(60.0)) < 1e-6


def test_camera_box_gz_sensor_fields(tmpdir_factory):
    urdf = _render_camera_box(
        tmpdir_factory,
        "camera_box_gz_fields",
        [
            {
                "type": "camera_box",
                "name": "rear_camera",
                "parent_link": "cover_link",
                "resolution": "1280 720",
                "fps": 15,
                "fov": 90,
            }
        ],
    )
    sensor = _sensor(urdf, "rear_camera_color")
    assert _text(sensor, "topic") == "rear_camera/image_raw"
    assert float(_text(sensor, "update_rate")) == 15.0
    assert int(_text(sensor, "width")) == 1280 and int(_text(sensor, "height")) == 720
    assert abs(float(_text(sensor, "horizontal_fov")) - math.radians(90.0)) < 1e-6


def test_camera_box_gz_sensor_namespace(tmpdir_factory):
    fixture = tmpdir_factory.mktemp("camera_box_gz_ns").join("robot.urdf.xacro")
    with open(str(fixture), mode="w", encoding="utf-8") as file:
        file.write(
            '<robot name="r" xmlns:xacro="http://wiki.ros.org/xacro">'
            '<link name="cover_link"/>'
            '<xacro:include filename="$(find husarion_components_description)'
            '/urdf/camera_box.urdf.xacro"/>'
            '<xacro:camera_box parent_link="cover_link" robot_namespace="robot"/>'
            "</robot>"
        )
    sensor = _sensor(xacro.process_file(str(fixture)), "robot/camera_color")
    assert _text(sensor, "topic") == "robot/camera/image_raw"
    assert _text(sensor, "gz_frame_id") == "robot/camera_optical_frame"


def _render_sim(tmpdir_factory, folder, entries):
    # use_sim=True: realsense_d435 has its color/depth frames only with nominal extrinsics.
    tmp = tmpdir_factory.mktemp(folder)
    config_path = tmp.join("components.yaml")
    with open(str(config_path), mode="w", encoding="utf-8") as file:
        yaml.dump({"components": entries}, file)
    robot = tmp.join("robot.urdf.xacro")
    with open(str(robot), mode="w", encoding="utf-8") as file:
        file.write(
            '<robot name="r" xmlns:xacro="http://wiki.ros.org/xacro">'
            '<link name="cover_link"/>'
            '<xacro:include filename="$(find husarion_components_description)'
            '/urdf/components.urdf.xacro" ns="c"/>'
            f'<xacro:c.create_components components_config_path="{config_path}" use_sim="True"/>'
            "</robot>"
        )
    return xacro.process_file(str(robot))


def _joint_rotation(joint):
    r, p, y = _origin(joint)[1]
    cr, sr, cp, sp, cy, sy = (
        math.cos(r),
        math.sin(r),
        math.cos(p),
        math.sin(p),
        math.cos(y),
        math.sin(y),
    )
    rot = [
        [cy * cp, cy * sp * sr - sy * cr, cy * sp * cr + sy * sr],
        [sy * cp, sy * sp * sr + cy * cr, sy * sp * cr - cy * sr],
        [-sp, cp * sr, cp * cr],
    ]
    return rot, _origin(joint)[0]


def _transform(urdf, from_link, to_link):
    """Rotation and translation of to_link in from_link, walking fixed joints either way."""
    edges = {}
    for joint in urdf.getElementsByTagName("joint"):
        if not joint.getElementsByTagName("parent"):
            continue  # ros2_control <joint> entries
        parent = joint.getElementsByTagName("parent")[0].getAttribute("link")
        child = joint.getElementsByTagName("child")[0].getAttribute("link")
        rot, xyz = _joint_rotation(joint)
        edges.setdefault(parent, []).append((child, rot, xyz))
        inv = [[rot[j][i] for j in range(3)] for i in range(3)]
        edges.setdefault(child, []).append(
            (parent, inv, [-sum(inv[i][k] * xyz[k] for k in range(3)) for i in range(3)])
        )
    identity = [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]]
    stack, seen = [(from_link, identity, [0.0, 0.0, 0.0])], {from_link}
    while stack:
        link, rot, xyz = stack.pop()
        if link == to_link:
            return rot, xyz
        for nxt, r, t in edges.get(link, []):
            if nxt in seen:
                continue
            seen.add(nxt)
            nrot = [
                [sum(rot[i][k] * r[k][j] for k in range(3)) for j in range(3)] for i in range(3)
            ]
            nxyz = [xyz[i] + sum(rot[i][k] * t[k] for k in range(3)) for i in range(3)]
            stack.append((nxt, nrot, nxyz))
    raise AssertionError(f"no path {from_link} -> {to_link}")


def _assert_cameras_stamp_optical_frame_of_mount(urdf):
    # A gz camera looks along +x of the link it is mounted on, while ROS images and depth
    # are read in an optical frame (z forward, x right, y down) at the same point.
    optical = [[0.0, 0.0, 1.0], [-1.0, 0.0, 0.0], [0.0, -1.0, 0.0]]
    checked = 0
    for gazebo in urdf.getElementsByTagName("gazebo"):
        for sensor in gazebo.getElementsByTagName("sensor"):
            if "camera" not in sensor.getAttribute("type"):
                continue
            mount = gazebo.getAttribute("reference")
            optical_ids = sensor.getElementsByTagName("optical_frame_id")
            frame = (
                optical_ids[0] if optical_ids else sensor.getElementsByTagName("gz_frame_id")[0]
            )
            rot, xyz = _transform(urdf, mount, frame.firstChild.data)
            name = sensor.getAttribute("name")
            assert all(abs(v) < 1e-6 for v in xyz), (name, xyz)
            assert all(
                abs(rot[i][j] - optical[i][j]) < 1e-3 for i in range(3) for j in range(3)
            ), (name, rot)
            checked += 1
    return checked


def test_cameras_stamp_the_optical_frame_of_their_mount(tmpdir_factory):
    urdf = _render_sim(
        tmpdir_factory,
        "cameras_optical",
        [
            {"type": t, "name": n, "parent_link": "cover_link"}
            for t, n in [
                ("orbbec_astra", "astra"),
                ("realsense_d435", "realsense"),
                ("zed_m", "zed"),
                ("oak_d_pro", "oak"),
                ("oak_d_pro_poe", "oak_poe"),
                ("oak_1_lite", "oak1"),
                ("camera_box", "usb"),
            ]
        ],
    )
    assert _assert_cameras_stamp_optical_frame_of_mount(urdf) == 12


def test_kinova_wrist_camera_stamps_the_optical_frame_of_its_mount(tmpdir_factory):
    # kortex_description is installed only for HUSARION_ROS_BUILD_TYPE=simulation.
    try:
        get_package_share_directory("kortex_description")
    except LookupError:
        pytest.skip("kortex_description not installed")
    urdf = _render_sim(
        tmpdir_factory,
        "kinova_optical",
        [{"type": "kinova_gen3_6dof_vision", "name": "kinova", "parent_link": "cover_link"}],
    )
    assert _assert_cameras_stamp_optical_frame_of_mount(urdf) == 1


def test_oak_1_has_no_depth(tmpdir_factory):
    urdf = _render_sim(
        tmpdir_factory, "oak_1", [{"type": "oak_1_lite", "parent_link": "cover_link"}]
    )
    types = [s.getAttribute("type") for s in urdf.getElementsByTagName("sensor")]
    assert types == ["camera"]


def test_lidars_without_names_do_not_clash(tmpdir_factory):
    # gz rejects the whole robot when two sensors share a name.
    urdf = _render_sim(
        tmpdir_factory,
        "lidars",
        [
            {"type": "rplidar_s3", "parent_link": "cover_link"},
            {"type": "ouster_os0_64", "parent_link": "cover_link"},
            {"type": "velodyne_puck", "parent_link": "cover_link"},
        ],
    )
    names = [s.getAttribute("name") for s in urdf.getElementsByTagName("sensor")]
    assert len(names) == 3 and len(set(names)) == 3, names


def test_manipulators_use_the_current_gz_ros2_control_plugin(tmpdir_factory):
    # gz_ros2_control dropped the ign_ros2_control/IgnitionSystem alias after Jazzy.
    entries = [
        {"type": "ur5e", "name": "arm", "parent_link": "cover_link"},
        {"type": "robotiq_2f_85", "name": "grip", "parent_link": "arm_tool0"},
    ]
    try:
        get_package_share_directory("kortex_description")
        entries.append({"type": "kinova_gen3_6dof", "name": "kv", "parent_link": "cover_link"})
    except LookupError:
        pass
    urdf = _render_sim(tmpdir_factory, "ros2_control_plugins", entries)
    plugins = {
        rc.getAttribute("name"): _text(rc.getElementsByTagName("hardware")[0], "plugin")
        for rc in urdf.getElementsByTagName("ros2_control")
    }
    assert plugins["arm_ur5e"] == "gz_ros2_control/GazeboSimSystem", plugins
    assert plugins["grip_2f_85"] == "gz_ros2_control/GazeboSimSystem", plugins
    assert "ign_ros2_control/IgnitionSystem" not in plugins.values(), plugins


def test_spawners_do_not_use_the_namespace_flag():
    # spawner --namespace is deprecated in Jazzy and removed in Lyrical.
    launch_dir = os.path.join(
        get_package_share_directory("husarion_components_description"), "launch"
    )
    for name in os.listdir(launch_dir):
        if not name.endswith(".py"):  # e.g. __pycache__ after importing gz_components
            continue
        with open(os.path.join(launch_dir, name), encoding="utf-8") as file:
            assert '"--namespace"' not in file.read(), name


def _gz_components_module():
    import importlib.util

    path = os.path.join(husarion_components_description, "launch", "gz_components.launch.py")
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
                husarion_components_description,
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
            husarion_components_description,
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
