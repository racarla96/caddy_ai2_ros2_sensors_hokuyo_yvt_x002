cmake_minimum_required(VERSION 3.8)
project(caddy_ai2_ros2_sensors_hokuyo_yvt_x002)

find_package(ament_cmake REQUIRED)

# --- Vendored driver (git submodule) -------------------------------------------------------
# colcon does not discover packages nested inside another package, so hokuyo3d is built here with
# ExternalProject using its own CMakeLists and installed into this package's prefix (same pattern
# as caddy_ai2_ros2_sensors_rs_helios_5515). `ros2 run hokuyo3d hokuyo3d_node` then works.
include(ExternalProject)

set(HOKUYO3D_DIR ${CMAKE_CURRENT_SOURCE_DIR}/third_party/hokuyo3d)
if(NOT EXISTS ${HOKUYO3D_DIR}/CMakeLists.txt)
  message(FATAL_ERROR
    "Missing ${HOKUYO3D_DIR}. Run: git submodule update --init --recursive")
endif()

set(HOKUYO3D_STAGE ${CMAKE_CURRENT_BINARY_DIR}/hokuyo3d_stage)
string(REPLACE ":" "\;" HOKUYO3D_PREFIX_PATH "$ENV{CMAKE_PREFIX_PATH}")

ExternalProject_Add(hokuyo3d_ep
  SOURCE_DIR ${HOKUYO3D_DIR}
  BINARY_DIR ${CMAKE_CURRENT_BINARY_DIR}/hokuyo3d_build
  CMAKE_ARGS
    -DCMAKE_INSTALL_PREFIX=${HOKUYO3D_STAGE}
    -DCMAKE_BUILD_TYPE=Release
    "-DCMAKE_PREFIX_PATH=${HOKUYO3D_PREFIX_PATH}"
  INSTALL_DIR ${HOKUYO3D_STAGE}
  BUILD_ALWAYS ON)

install(DIRECTORY ${HOKUYO3D_STAGE}/ DESTINATION . USE_SOURCE_PERMISSIONS)

install(DIRECTORY config launch rviz description bringup
  DESTINATION share/${PROJECT_NAME})

ament_package()
