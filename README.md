# husarion_components_description

URDF models of the sensors, mounts and manipulators you can put on a Husarion robot.

You list the components in a YAML file, and the robot's description package (for example
`rosbot_description`) adds them to the robot's URDF. In Gazebo the sensors publish on the
same topics as their real drivers.

The repository holds two packages:

| Package                           | Contents                                                     | Used by                    |
| --------------------------------- | ------------------------------------------------------------ | -------------------------- |
| `husarion_components_description` | URDF/xacro, meshes, controller configs, component aliases    | robot and simulation       |
| `husarion_components_gazebo`      | `gz_*` launch files and Gazebo bridge configs (`ros_gz`, controllers, `depth_image_proc`) | simulation only |

## Build

```bash
mkdir -p ros2_ws/src && cd ros2_ws
git clone https://github.com/husarion/husarion_components_description.git src/husarion_components_description

rosdep update --rosdistro $ROS_DISTRO
rosdep install -i --from-path src --rosdistro $ROS_DISTRO -y
colcon build
```

`rosdep install --from-path src` installs the dependencies of both packages, Gazebo included.
For a robot build without Gazebo, limit it to the packages you need:

```bash
rosdep install -i --rosdistro $ROS_DISTRO -y \
  --from-paths $(colcon list --packages-up-to <robot_package> --paths-only)
colcon build --packages-up-to <robot_package>
```

or put a `COLCON_IGNORE` file in `src/husarion_components_description/husarion_components_gazebo`
(rosdep and colcon both skip that directory then).

Builds on ROS 2 Humble, Jazzy and Lyrical. On Lyrical there is no `kortex_description`
release yet, so the Kinova manipulators work only if you build it from source.
On Humble there is no `parallel_gripper_controller`, so the Robotiq gripper has no controller
in simulation.

## Adding components

```yaml
components:
  - type: rplidar_s3
    parent_link: cover_link
    xyz: 0.0 0.0 0.2
    rpy: 0.0 0.0 0.0

  - type: zed_x
    name: front
    parent_link: camera_mount_link
    xyz: -0.01 0.0 0.02
```

| Field         | Required | Description                                                         |
| ------------- | -------- | ------------------------------------------------------------------- |
| `type`        | yes      | a name or code from the tables below, or `custom`                   |
| `parent_link` | yes      | the robot link the component is attached to                        |
| `name`        | no       | prefix for the component's frames and topics, so two of the same device don't clash |
| `xyz`         | no       | position on `parent_link` in metres, default `0.0 0.0 0.0`          |
| `rpy`         | no       | rotation in radians, default `0.0 0.0 0.0`                          |

## Supported components

In `type:` use the name (recommended) or the code; both work. In simulation an unknown
`type` is reported with a warning in the launch log.

**Cameras**

| Name | Code | Device |
| ---- | ---- | ------ |
| orbbec_astra | CAM01 | Orbbec Astra |
| realsense_d435 | CAM02 | Intel RealSense D435 |
| realsense_d555 | CAM07 | Intel RealSense D555 |
| zed_2 / zed_2i / zed_m / zed_x | CAM03 / CAM04 / CAM05 / CAM06 | Stereolabs ZED 2 / 2i / Mini / X |
| oak_d_pro | CAM11 | Luxonis OAK-D Pro |
| oak_d_pro_poe | CAM12 | Luxonis OAK-D Pro PoE |
| oak_d_cm4_poe | CAM08 | Luxonis OAK-D CM4 PoE |
| oak_d_s2_poe | CAM10 | Luxonis OAK-D S2 PoE |
| oak_1_poe | CAM09 | Luxonis OAK-1 PoE |
| oak_d_lite | | Luxonis OAK-D Lite |
| oak_1 / oak_1_lite | | Luxonis OAK-1 / OAK-1 Lite |
| camera_box | | any camera without a 3D model, drawn as a box |

**Lidars**

| Name | Code | Device |
| ---- | ---- | ------ |
| rplidar_s1 / rplidar_s2 / rplidar_s3 | LDR01 / LDR02 / LDR06 | Slamtec RPLIDAR S1 / S2 / S3 |
| rplidar_a2m12 / rplidar_a3 | LDR03 / LDR04 | Slamtec RPLIDAR A2M12 / A3 |
| rplidar_c1 | | Slamtec RPLIDAR C1 |
| ouster_os0_32 / \_64 / \_128 | LDR10 / LDR11 / LDR12 | Ouster OS0 (32, 64, 128 beams) |
| ouster_os1_32 / \_64 / \_128 | LDR13 / LDR14 / LDR15 | Ouster OS1 |
| ouster_os2_32 / \_64 / \_128 | LDR16 / LDR17 / LDR18 | Ouster OS2 |
| ouster_osdome_64 / \_128 | LDR40 / LDR41 | Ouster OSDome |
| velodyne_puck | LDR20 | Velodyne Puck |
| velodyne_alpha_prime | LDR22 | Velodyne Alpha Prime |
| livox_mid360 | LDR50 | Livox MID-360 |

**Mounts**

| Name | Code | Device |
| ---- | ---- | ------ |
| cover_access_panel | DEV01 | User compartment cover with quick access panel |
| carrying_handles | DEV02 | Carrying handles |
| mounting_plate | DEV03 | Mounting plate for rails |
| frame_370 / frame_170 | DEV04H / DEV04L | 370 mm / 170 mm sensor frame |
| pillar_350 | DEV05 | 350 mm sensor pillar |
| basket_railings | DEV06 | Basket on railings |
| gate_small / gate_small_rotated / gate_large | DEV07 / DEV07T / DEV09 | Sensor gates |
| rack | RCK | Rack of aluminium profiles |

**Manipulators and grippers** (simulation only; on a real robot see
[the manipulator docs](https://husarion.com/manuals/panther/manipulators))

| Name | Code | Device |
| ---- | ---- | ------ |
| ur3e / ur5e | MAN01 / MAN02 | Universal Robots UR3e / UR5e |
| kinova_gen3_6dof / kinova_gen3_6dof_vision | MAN04 / MAN05 | Kinova Gen3 6DoF, without / with wrist camera |
| kinova_gen3_7dof / kinova_gen3_7dof_vision | MAN06 / MAN07 | Kinova Gen3 7DoF, without / with wrist camera |
| robotiq_2f_85 | GRP02 | Robotiq 2F-85 gripper |

**Other**

| Name | Code | Device |
| ---- | ---- | ------ |
| teltonika | ANT02 | Teltonika 003R-00253 GPS antenna |
| wibotic_receiver | WCH01 | WiBotic charging receiver |

`camera_box` and `rack` take extra fields, described in
[docs/components.md](docs/components.md) along with the simulated topics and the
direct xacro include. Where `xyz` puts each sensor (screw hole, centre between the holes, or
centre of the base) is shown in [docs/mounting.md](docs/mounting.md).

## Your own component

Use `type: custom` to add your own xacro and meshes:

```yaml
components:
  - type: custom
    package: my_robot_description
    file: urdf/my_sensor.urdf.xacro
    name: my_sensor
    parent_link: cover_link
    xyz: 0.0 0.0 0.1
```

| Field        | Required | Description                                                                   |
| ------------ | -------- | ----------------------------------------------------------------------------- |
| `file`       | yes      | your xacro, relative to `package`, or an absolute path if `package` is left out |
| `package`    | no       | the ROS package that holds `file`; recommended, so the config works on other machines |
| `macro_name` | no       | the macro to call in `file`, default `custom_component`                       |

The macro must take the standard parameters `parent_link`, `xyz`, `rpy`, `component_name`,
`robot_namespace`, `use_tf_prefix` and `component`, which holds the whole YAML entry, so you
can add fields of your own. Refer to meshes as
`package://my_robot_description/meshes/...`. Start from the template in
[urdf/custom_component_example.urdf.xacro](husarion_components_description/urdf/custom_component_example.urdf.xacro).
