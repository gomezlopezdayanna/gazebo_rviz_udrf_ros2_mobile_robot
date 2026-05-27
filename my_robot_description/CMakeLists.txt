cmake_minimum_required(VERSION 3.5)
project(my_robot_description)

find_package(ament_cmake REQUIRED)

install(
  DIRECTORY launch urdf meshes config rviz
  DESTINATION share/${PROJECT_NAME}
)

ament_package()
