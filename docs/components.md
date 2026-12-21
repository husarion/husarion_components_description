# Component details

Details for specific components, simulation and direct xacro use. For the list of
components and the config format, see the [README](../README.md).

## Frames and the mounting point

Every component description follows these rules:

1. **The manufacturer's frames come first.** Frame names, poses and the tree are the ones the
   manufacturer's ROS description or driver uses (`realsense2_description`, `zed_description`,
   `depthai_descriptions`, ouster-ros, ...), so the driver's data lands in the right place. A
   deliberate difference is written next to it and covered by a test.
2. **`xyz` / `rpy` place the mounting point.** When the manufacturer already has a frame there,
   that frame is it (RealSense `<name>_bottom_screw_frame`, ZED `<name>_camera_link`). When it
   has none, the description adds `<name>_mount_link`.
3. **Several screw holes: the geometric centre of the hole pattern**, e.g. the midpoint of a
   VESA pair of M4 holes, not one of the holes. The mounting frame keeps the axes of the
   sensor body (x forward, y left, z up).
4. **`<name>_link` is not always the mounting point.** If the manufacturer defines a frame
   called that, it keeps the manufacturer's meaning (RealSense: the depth start point; OAK: the
   RGB camera). Lidars with no such frame use `<name>_link` as the mounting point.

| Component | `xyz` places | Manufacturer frames |
| --------- | ------------ | ------------------- |
| rplidar_* | `<name>_link`, centre of the base | `laser` |
| velodyne_* | `<name>_link`, centre of the base | `velodyne` |
| ouster_* | `<name>_link` = `os_sensor`, centre of the base | `os_sensor`, `os_lidar`, `os_imu` |
| livox_mid360 | `<name>_link`, centre of the base | `livox_frame` |
| realsense_d435, realsense_d555 | `<name>_bottom_screw_frame`, the 1/4-20 hole | `<name>_link`, depth / infra / color frames |
| zed_* | `<name>_camera_link`, the 1/4-20 hole | `zed_description` frames |
| oak_* | `<name>_mount_link`, centre of the M4 holes | `<name>_link` (RGB camera), `depthai_descriptions` frames |

Pictures of each mounting point: [mounting.md](mounting.md).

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

## Luxonis OAK (`oak_d_pro`, `oak_d_pro_poe`, `oak_d_s2_poe`, `oak_d_cm4_poe`, `oak_1_poe`)

These OAK cameras are drawn with Husarion meshes (`urdf/luxonis_oak.urdf.xacro`); their frames are
the ones depthai stamps (`<name>_rgb_camera_optical_frame`, `<name>_left_…`, `<name>_right_…`;
the default name is `oak`), following `depthai_descriptions`. `oak_d_lite`, `oak_1` and
`oak_1_lite` still use the `depthai_descriptions` meshes.

`xyz` places `<name>_mount_link`, the centre of the M4 holes on the back face, with the axes
of the camera (x forward, y left, z up). `<name>_link` is the RGB camera on the front face, as in
`depthai_descriptions`. From `<name>_link` the mounting point is at (measured on the Luxonis
enclosure STEP files linked from `depthai-hardware`):

| Type | M4 holes | `<name>_mount_link` x / y / z [mm] |
| ---- | -------- | ---------------------------------- |
| oak_d_pro (CAM11) | 2, 75 mm apart | -22.9 / 0.0 / -4.8 |
| oak_d_pro_poe (CAM12), oak_d_s2_poe (CAM10) | 2, 75 mm apart | -31.4 / 0.0 / +1.0 |
| oak_d_cm4_poe (CAM08) | 4, 75 x 35 mm | -29.7 / +33.5 / -7.0 |
| oak_1_poe (CAM09) | 4, 45 x 37.5 mm | -31.0 / 0.0 / 0.0 |
| oak_d_lite | 2, 75 mm apart | -14.9 / 0.0 / -0.5 |
| oak_1, oak_1_lite | 2, 25 mm apart | -22.8 / 0.0 / -7.7 |

Before this, `xyz` placed `<name>_link`. To keep a camera where it was, add the offset above to
its `xyz` (for `rpy` 0).

- `oak_d_pro_poe` (CAM12) has the S2 PoE enclosure (board NG9097, 111 x 40 x 31.3 mm, Luxonis'
  datasheet) and its frames; the projector window is not drawn and there is no IMU frame.
- `oak_d_cm4_poe` (CAM08): the stereo cameras are 90 mm apart with the RGB camera 13 mm from the
  right one (left +77 mm, right -13 mm; Luxonis' `depthai-boards` OAK-D-CM4-POE.json), not at the
  +-37.5 mm `depthai_descriptions` 2.13 uses for every model.
- `oak_1_poe` (CAM09) has a single RGB camera: no stereo frames and no depth in simulation.

## Stereolabs ZED 2 / 2i / X (`zed_2`, `zed_2i`, `zed_x`)

Drawn with Husarion meshes (`urdf/stereolabs_zed_camera.urdf.xacro`). The frames follow
`zed_description` 0.2.0, which `test_zed_frames_match_zed_description` checks. `xyz` places
`<name>_camera_link`, the tripod screw hole on the bottom. ZED M uses the `zed_description` mesh.

## Intel RealSense D555 (`realsense_d555`, `CAM07`)

Frames as for the D435: `xyz` places `<name>_bottom_screw_frame` (the tripod hole on the bottom),
`<name>_link` is the depth start point of the left IR imager. The D555 datasheet doesn't give that
point, so the D455 values from `realsense2_description` are used (same D450 optical module):
4.65 mm behind the front face. The depth, infra and color frames exist in simulation only (the
driver publishes them on the robot); there are no IMU frames yet.

## Ouster OS2 and OSDome

`os_lidar` is 78.296 mm above the base on the OS2 (Rev7 datasheet drawing; older units, e.g.
OS-2-32-U0, report 74.296 mm) and 47.824 mm on the OSDome; check the unit's own
`lidar_intrinsics` for the exact value. The OSDome sees a hemisphere: from the horizontal plane up
to the zenith (`ouster_osdome_64` / `_128`, LDR40 / LDR41).

## Livox MID-360 (`livox_mid360`, `LDR50`)

`livox_frame` is 47 mm above the bottom mounting surface, x away from the M12 connector
(livox_ros_driver2 stamps the cloud and the IMU in it). In Gazebo the non-repetitive scan pattern
is approximated with a regular grid of a similar point count (40 x 500 rays, -7 to +52 deg, 10 Hz).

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

`husarion_components_gazebo/launch/gz_components.launch.py` bridges each sensor's Gazebo topics to ROS under the names
and frames its vendor's ROS 2 driver uses, so the same config works in simulation and on the
robot. `<name>` is the component's `name` (the default in brackets), prefixed by the robot
namespace.

| Type | Topics | Frame | Driver |
| ---- | ------ | ----- | ------ |
| rplidar_* | `scan` | `laser` | rplidar_ros |
| ouster_* | `ouster/points` | `os_lidar` | ouster-ros |
| velodyne_puck, velodyne_alpha_prime | `velodyne_points` | `velodyne` | velodyne |
| livox_mid360 | `livox/lidar` (PointCloud2, `xfer_format: 0`) | `livox_frame` | livox_ros_driver2 |
| orbbec_astra (`camera`) | `<name>/color/image_raw`, `<name>/depth/image_raw`, `<name>/depth/points` + `camera_info` | `<name>_color_optical_frame`, `<name>_depth_optical_frame` | OrbbecSDK_ROS2 |
| realsense_d435, realsense_d555 (`camera`) | `<name>/color/image_raw`, `<name>/depth/image_rect_raw`, `<name>/depth/color/points` + `camera_info` | `<name>_color_optical_frame`, `<name>_depth_optical_frame` | realsense-ros with `camera_namespace:=''` |
| zed_* (`zed`) | `<name>/zed_node/rgb/color/rect/image`, `<name>/zed_node/depth/depth_registered`, `<name>/zed_node/point_cloud/cloud_registered` + `camera_info` | `<name>_left_camera_frame_optical` | zed-ros2-wrapper v5.1+ |
| oak_* (`oak`) | `<name>/rgb/image_raw`, `<name>/stereo/image_raw` (aligned to RGB), `<name>/points` + `camera_info`; OAK-1 models (incl. OAK-1 PoE) RGB only | `<name>_rgb_camera_optical_frame` | depthai-ros, husarion-depthai snap |
| camera_box (`camera`) | `<name>/image_raw` + `camera_info` | `<name>_optical_frame` | usb_cam, v4l2_camera |
| kinova_gen3_*_vision (`kinova`) | `<name>/color/image_raw`, `<name>/depth/image_raw`, `<name>/depth/color/points` + `camera_info` | `<name>_camera_color_frame` | kinova_vision |
| teltonika (`gps`) | `<name>/fix` | `<name>_antenna` | |

Point clouds of depth cameras come from `depth_image_proc`, not from Gazebo: a gz depth
camera stamps its cloud with the optical frame but fills it with x forward, so the cloud
would be turned 90 degrees. The simulated clouds have `x y z` only; the lidar clouds have
`x y z intensity ring` and no per-point time.

A component `type` the package doesn't know (e.g. a typo) is skipped in the URDF and reported
with a warning in the simulation launch log.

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
