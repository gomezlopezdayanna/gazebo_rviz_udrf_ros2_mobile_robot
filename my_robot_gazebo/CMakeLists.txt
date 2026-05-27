cmake_minimum_required(VERSION 3.5)
project(my_robot_gazebo)

find_package(ament_cmake REQUIRED)

# Instalar todos los directorios del paquete
install(
  DIRECTORY
    launch
    worlds
    urdf
    config
  DESTINATION share/${PROJECT_NAME}
)

ament_package()
