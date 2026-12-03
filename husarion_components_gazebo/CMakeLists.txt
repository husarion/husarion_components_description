cmake_minimum_required(VERSION 3.11)
project(husarion_components_gazebo)

find_package(ament_cmake REQUIRED)

install(DIRECTORY launch config DESTINATION share/${PROJECT_NAME})

if(BUILD_TESTING)
  find_package(ament_cmake_pytest REQUIRED)
  ament_add_pytest_test(test_gz_components test/test_gz_components.py TIMEOUT
                        60 WORKING_DIRECTORY ${CMAKE_SOURCE_DIR})
endif()

ament_package()
