^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
Changelog for package husarion_components_description
^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

Forthcoming
-----------
* Add Ouster OSDome-64/128 (LDR40/41); OS2 lidar origin at 78.296 mm (Rev7), Husarion meshes with the connector on the sensor frame's -x
* Add Livox MID-360 (LDR50)
* Add Intel RealSense D555 (CAM07)
* Add tests for mesh paths and gz bridge topics
* Describe ZED 2/2i/X, OAK-D Pro (CAM11) and OAK-D Pro PoE (CAM12) with Husarion meshes (frames unchanged, checked against zed_description / depthai_descriptions)
* Add Luxonis OAK-D CM4 PoE (CAM08), OAK-1 PoE (CAM09) and OAK-D S2 PoE (CAM10)
* Warn about unknown component types in simulation
* Make the OS2, OSDome, MID-360 and OAK mesh materials non-metallic for Gazebo
* Breaking: OAK ``xyz`` (all models) places the new ``<name>_mount_link`` (centre of the M4 holes) instead of ``<name>_link``; add the offset from docs/components.md to keep a camera in place
* Add Ouster ``os_sensor`` and ``os_imu`` frames (ouster-ros frame tree)
* Document the frame rules: manufacturer frames first, ``xyz`` on the mounting point

0.1.1 (2026-06-29)
------------------
* Add readable component-type names
* Add LPX-E3/T1, Velodyne & Astra meshes; improve RPLidar meshes (`#23 <https://github.com/husarion/husarion_components_description/issues/23>`_)
* rack example (`#22 <https://github.com/husarion/husarion_components_description/issues/22>`_)
* Add all rplidar mesh models
* Add custom component type for user URDF/mesh (`#21 <https://github.com/husarion/husarion_components_description/issues/21>`_)
* Use upstream zed_description for ZED camera URDF (`#20 <https://github.com/husarion/husarion_components_description/issues/20>`_)
* Rails elements (`#17 <https://github.com/husarion/husarion_components_description/issues/17>`_)
* Fix os0-32 ranges (`#16 <https://github.com/husarion/husarion_components_description/issues/16>`_)
* Add reling component (`#15 <https://github.com/husarion/husarion_components_description/issues/15>`_)
* Contributors: Dawid Kmak, Jakub Delicat, Rafal Gorecki, rafal-gorecki

0.1.0 (2025-12-12)
------------------
* Add tf_prefix arg and fix depthai reference frame for camera (`#14 <https://github.com/husarion/husarion_components_description/issues/14>`_)
* Add meshes (`#13 <https://github.com/husarion/husarion_components_description/issues/13>`_)
  * Add Ouster mesh
  * Add wibotic meshes and fixes
  * Make wibotic station more universal (change root_link, edit height of elements)
  * apriltag_height -> apriltag_mount_height
* Fixed teltonika antenna link (`#12 <https://github.com/husarion/husarion_components_description/issues/12>`_)
* Replace / with _ in bridge node name (`#11 <https://github.com/husarion/husarion_components_description/issues/11>`
* Big clean up +  frame standarization (`#9 <https://github.com/husarion/husarion_components_description/issues/9>`_)
* Fix default device_name
* Add missing lidar
* Fix ouster visual (`#6 <https://github.com/husarion/husarion_components_description/issues/6>`_)
* Contributors: Dawid Kmak, Jakub Delicat, Rafal Gorecki, husarafal

0.0.2 (2025-08-06)
------------------
* Fix stereolabs zed origin (`#7 <https://github.com/husarion/husarion_components_description/issues/7>`_)
* Zed add CAM05 and update ZED urdf (`#5 <https://github.com/husarion/husarion_components_description/issues/5>`_)
* fix rplidar visual (`#4 <https://github.com/husarion/husarion_components_description/issues/4>`_)
* Add visuals (`#2 <https://github.com/husarion/husarion_components_description/issues/2>`_)
* Move code from ros_components_description (`#1 <https://github.com/husarion/husarion_components_description/issues/1>`_)
* Initial commit
* Contributors: Dawid Kmak, Dominik Nowak, Rafal Gorecki
