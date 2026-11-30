# Component details

Details for specific components, simulation and direct xacro use. For the list of
components and the config format, see the [README](../README.md).

## Camera with no 3D model (`camera_box`)

`camera_box` is for a camera with no 3D model, such as a small USB camera. `xyz` and `rpy`
place the centre of the lens; `rpy: 0.0 0.0 0.0` looks forward and is level. The box
extends back from the lens. `size` is the depth, width and height in metres, default
`0.03 0.08 0.03`. The frames are `<name>_link` (x out of the lens) and
`<name>_optical_frame` (z out of the lens); the default name is `camera`, so a camera
node that stamps `camera_optical_frame` needs no change. In Gazebo it publishes
`<name>/image_raw` and `<name>/camera_info` (the usb_cam / v4l2_camera topics), stamped
`<name>_optical_frame`. `resolution` (width and height in pixels, default `640 480`), `fps`
(default `30`) and `fov` (horizontal, in degrees, default `60`) set the simulated image.

```yaml
  - type: camera_box
    parent_link: cover_link
    xyz: 0.20 0.0 0.05
    rpy: 0.0 0.0 0.0
    size: 0.03 0.08 0.03
    resolution: 640 480
    fps: 30
    fov: 60
```

## OAK-D Pro PoE (`oak_d_pro_poe`, `CAM12`)

`oak_d_pro_poe` (CAM12) has the frames depthai stamps (`<name>_rgb_camera_optical_frame`,
`<name>_left_…`, `<name>_right_…`; the default name is `oak`) and is drawn with depthai's OAK-D S2
PoE mesh, whose bounding box is the Pro PoE's 111 x 40 x 31.3 mm. `xyz` places `<name>_link`, on the RGB
camera's axis 1.7 mm behind the front face. From it (x forward, y left, z up) the M4 mounting
holes are at x -29.6, y ±37.5, z +1.0 mm and the 1/4-20 tripod hole at x -15.5, y -37.5,
z -29.5 mm (see the comment in `urdf/components.urdf.xacro` for the sources).

## Rack (`rack`, `RCK`)

A rack built from 20 x 20 mm V-slot profiles. `elements` lists the profiles, each with its
`length` in metres along its x axis and its `xyz` / `rpy` relative to `<name>_mount_link`
(the default name is `rack`):

```yaml
  - type: rack
    name: rack
    parent_link: mount_link
    xyz: 0.0 0.0 0.0
    rpy: 0.0 0.0 0.0
    elements:
      - length: 0.42
        xyz: 0.185 0.0 0.21
        rpy: 0.0 0.0 1.5708
      - length: 0.2
        xyz: 0.185 0.2 0.1
        rpy: 0.0 1.5708 0.0
```

## Simulation

`launch/gz_components.launch.py` bridges each sensor's Gazebo topics to ROS under the names
and frames its vendor's ROS 2 driver uses, so the same config works in simulation and on the
robot. `<name>` is the component's `name` (the default in brackets), prefixed by the robot
namespace.

| Type | Topics | Frame | Driver |
| ---- | ------ | ----- | ------ |
| rplidar_* | `scan` | `laser` | rplidar_ros |
| ouster_* | `ouster/points` | `os_lidar` | ouster-ros |
| velodyne_puck | `velodyne_points` | `velodyne` | velodyne |
| orbbec_astra (`camera`) | `<name>/color/image_raw`, `<name>/depth/image_raw`, `<name>/depth/points` + `camera_info` | `<name>_color_optical_frame`, `<name>_depth_optical_frame` | OrbbecSDK_ROS2 |
| realsense_d435 (`camera`) | `<name>/color/image_raw`, `<name>/depth/image_rect_raw`, `<name>/depth/color/points` + `camera_info` | `<name>_color_optical_frame`, `<name>_depth_optical_frame` | realsense-ros with `camera_namespace:=''` |
| zed_* (`zed`) | `<name>/zed_node/rgb/color/rect/image`, `<name>/zed_node/depth/depth_registered`, `<name>/zed_node/point_cloud/cloud_registered` + `camera_info` | `<name>_left_camera_frame_optical` | zed-ros2-wrapper v5.1+ |
| oak_* (`oak`) | `<name>/rgb/image_raw`, `<name>/stereo/image_raw` (aligned to RGB), `<name>/points` + `camera_info`; OAK-1 models RGB only | `<name>_rgb_camera_optical_frame` | depthai-ros, husarion-depthai snap |
| camera_box (`camera`) | `<name>/image_raw` + `camera_info` | `<name>_optical_frame` | usb_cam, v4l2_camera |
| kinova_gen3_*_vision (`kinova`) | `<name>/color/image_raw`, `<name>/depth/image_raw`, `<name>/depth/color/points` + `camera_info` | `<name>_camera_color_frame` | kinova_vision |
| teltonika (`gps`) | `<name>/fix` | `<name>_antenna` | |

Point clouds of depth cameras come from `depth_image_proc`, not from Gazebo: a gz depth
camera stamps its cloud with the optical frame but fills it with x forward, so the cloud
would be turned 90 degrees. The simulated clouds have `x y z` only; the lidar clouds have
`x y z intensity ring` and no per-point time.

## Direct xacro include

Instead of the config you can instantiate a component's macro directly in your own xacro:

```xml
<!-- include file with definition of xacro macro of the component -->
<xacro:include filename="$(find husarion_components_description)/urdf/slamtec_rplidar.urdf.xacro" ns="lidar" />

<!-- evaluate the macro and place the component on the robot -->
<xacro:lidar.slamtec_rplidar
  parent_link="cover_link"
  xyz="0.0 0.0 0.0"
  rpy="0.0 0.0 0.0" />
```

Common macro parameters:

- `component_name` [*string*, default: **''**] local namespace to distinguish two identical devices. Called `name` in the config.
- `parent_link` [*string*, default: **None**] parent link to which the component is attached.
- `xyz` [*float list*, default: **0.0 0.0 0.0**] translation between the component base and parent link, in **m**.
- `rpy` [*float list*, default: **0.0 0.0 0.0**] rotation between the parent link and component base, in **rad**.
- `robot_namespace` [*string*, default: **''**] global namespace common to the entire robot. Not present in the config.
- `model` [*string*, default: **''**] selects the manufacturer model variant. Not present in the config.
- `use_tf_prefix` [*bool*, default: **True**] use `robot_namespace` as a prefix for all frame_ids. Useful when every robot has its own tf tree. Not present in the config.

Some components define their own specific parameters - refer to their definition for more info.
