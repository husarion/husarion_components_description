# Mounting points

Where `xyz` / `rpy` of a component put the sensor, i.e. which point of the housing lands on
`parent_link + xyz`. The rules behind it are in
[components.md](components.md#frames-and-the-mounting-point).

Each picture is an RViz view of the component alone (`xyz` and `rpy` zero). **Thick axes:** the
frame `xyz` places (the mounting point). **Thin axes:** the manufacturer's sensor frame the driver
stamps its data in. Colours as in RViz: x red, y green, z up blue.

A mounting point is one of:

- **Screw hole**: the sensor has a single mounting thread (a 1/4-20 tripod hole); the frame is
  at the hole, on the housing face.
- **Centre between the holes**: the sensor has several mounting holes; the frame is at the
  geometric centre of the hole pattern, on the mounting face.
- **Centre of the base**: the frame is at the centre of the bottom face, on the sensor's axis.

## Lidars

| | |
| --- | --- |
| ![rplidar_s3](images/mounting/rplidar_s3.png) | **`rplidar_*`: centre of the base.** `<name>_link` is on the bottom face, on the rotation axis. Thin: `laser`. |
| ![velodyne_puck](images/mounting/velodyne_puck.png) | **`velodyne_*`: centre of the base.** `<name>_link` is on the bottom face, on the sensor axis. Thin: `velodyne`. |
| ![ouster_os1](images/mounting/ouster_os1.png) | **`ouster_*`: centre between the holes** of the base plate. `<name>_link` is Ouster's `os_sensor`. Thin: `os_lidar` (turned 180 deg about z) and `os_imu`. OS2 and OSDome have the same tree. |
| ![livox_mid360](images/mounting/livox_mid360.png) | **`livox_mid360`: centre between the holes** of the bottom face. Thin: `livox_frame`, 47 mm above it. |

## Cameras

| | |
| --- | --- |
| ![realsense_d435](images/mounting/realsense_d435.png) | **`realsense_d435`: screw hole.** `<name>_bottom_screw_frame` (RealSense's own frame) is the 1/4-20 hole on the bottom. Thin: `<name>_link`, the depth start point. |
| ![realsense_d555](images/mounting/realsense_d555.png) | **`realsense_d555`: screw hole.** As the D435: `<name>_bottom_screw_frame` at the 1/4-20 hole. Thin: `<name>_link`. |
| ![zed_2i](images/mounting/zed_2i.png) | **`zed_*`: screw hole.** `<name>_camera_link` (Stereolabs' frame) is the 1/4-20 hole on the bottom. Thin: `<name>_left_camera_frame`. |
| ![orbbec_astra](images/mounting/orbbec_astra.png) | **`orbbec_astra`: centre of the base** of the stand, under the camera. Thin: `<name>_color_frame`. |
| ![oak_d_pro](images/mounting/oak_d_pro.png) | **`oak_d_pro` (CAM11): centre between the holes**, the two M4 holes on the back face (75 mm apart). `<name>_mount_link`. Thin: `<name>_link`, the RGB camera. |
| ![oak_d_pro_poe](images/mounting/oak_d_pro_poe.png) | **`oak_d_pro_poe` (CAM12), `oak_d_s2_poe` (CAM10): centre between the holes**, the two M4 holes on the back face (75 mm apart). `<name>_mount_link`. Thin: `<name>_link`. |
| ![oak_d_cm4_poe](images/mounting/oak_d_cm4_poe.png) | **`oak_d_cm4_poe` (CAM08): centre between the holes**, the four M4 holes on the back face (75 x 35 mm). `<name>_mount_link`. Thin: `<name>_link`, 33.5 mm to the right. |
| ![oak_1_poe](images/mounting/oak_1_poe.png) | **`oak_1_poe` (CAM09): centre between the holes**, the four M4 holes on the back face (45 x 37.5 mm), right behind the camera. `<name>_mount_link`. Thin: `<name>_link`. |

Not following the rules yet: `oak_d_lite`, `oak_1` and `oak_1_lite` use the
`depthai_descriptions` macro, so `xyz` places `<name>_link`, the RGB camera.

## Regenerating the pictures

The pictures come from RViz with the package installed: one component under `cover_link`,
`robot_state_publisher`, and an RViz config with a RobotModel (alpha 0.4) and an Axes display per
frame (thick: length 0.035 m, radius 2.2 mm; thin: 0.02 m, 1 mm), white background, Orbit view
on the mounting frame. Use a separate `ROS_DOMAIN_ID` with
`ROS_AUTOMATIC_DISCOVERY_RANGE=LOCALHOST`, so that no robot on the network sees the
`/robot_description`.
