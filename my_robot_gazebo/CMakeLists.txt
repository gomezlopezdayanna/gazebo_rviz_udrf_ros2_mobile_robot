cmake_minimum_required(VERSION 3.5)
project(my_robot_gazebo)

find_package(ament_cmake REQUIRED)
find_package(ament_cmake_python REQUIRED)

# Instalar directorios del paquete
install(
  DIRECTORY
    launch
    worlds
    urdf
    config
  DESTINATION share/${PROJECT_NAME}
)

# Instalar scripts Python como ejecutables ROS 2 (sin extensión .py)
install(PROGRAMS scripts/teleop_custom.py
  RENAME teleop_custom
  DESTINATION lib/${PROJECT_NAME})

install(PROGRAMS scripts/line_follower_node.py
  RENAME line_follower_node
  DESTINATION lib/${PROJECT_NAME})

ament_package()
