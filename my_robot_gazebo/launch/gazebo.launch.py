"""
launch/gazebo.launch.py  — CORREGIDO
─────────────────────────────────────────────────────────────────────────────
FIX: ValueError: Unicode strings with encoding declaration are not supported.
  → Se lee el URDF con xacro (elimina la declaración XML automáticamente).
  → Si no tienes xacro, se usa Command(['xacro', urdf_file]) igual funciona
    porque xacro pasa el XML limpio sin la declaración encoding="utf-8".
 
Sensores simulados:
  • 2x Sharp GP2Y0A21    → /sharp_ir/left  /sharp_ir/right
  • 2x HC-SR04           → /ultrasonic/front  /ultrasonic/rear
  • 2x Seguidor de línea → /line_follower/left  /line_follower/right
  • 1x ESP32-CAM         → /esp32_cam/image_raw  /esp32_cam/camera_info
  • 1x IMU MPU-6050      → /imu/data
  • 1x RFID RC522        → /rfid/range
  • Odometría            → /odom  + TF odom→base_footprint
 
Uso:
  ros2 launch my_robot_gazebo gazebo.launch.py
  ros2 launch my_robot_gazebo gazebo.launch.py launch_rviz:=false
─────────────────────────────────────────────────────────────────────────────
"""
 
import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    IncludeLaunchDescription,
    TimerAction,
)
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
 
 
def generate_launch_description():
 
    # ── Directorios ──────────────────────────────────────────────────────
    pkg_gazebo     = get_package_share_directory('my_robot_gazebo')
    pkg_desc       = get_package_share_directory('my_robot_description')
    pkg_gazebo_ros = get_package_share_directory('gazebo_ros')
 
    # ── Rutas ────────────────────────────────────────────────────────────
    # IMPORTANTE: apunta a robot_gazebo_sensores.urdf en my_robot_description
    urdf_file  = os.path.join(pkg_desc, 'urdf', 'robot_gazebo_sensores.urdf')
    world_file = os.path.join(pkg_gazebo, 'worlds', 'robot_world.world')
    rviz_file  = os.path.join(pkg_desc,  'rviz',   'display.rviz')
 
    # ── Argumentos ───────────────────────────────────────────────────────
    declare_use_sim_time = DeclareLaunchArgument(
        'use_sim_time', default_value='true',
        description='Usar reloj de simulación')
 
    declare_world = DeclareLaunchArgument(
        'world', default_value=world_file,
        description='Archivo .world de Gazebo')
 
    declare_x = DeclareLaunchArgument('x_pose', default_value='0.0')
    declare_y = DeclareLaunchArgument('y_pose', default_value='0.0')
    declare_z = DeclareLaunchArgument('z_pose', default_value='0.05')
 
    declare_rviz = DeclareLaunchArgument(
        'launch_rviz', default_value='true',
        description='Lanzar RViz')
 
    # ── Configuraciones ──────────────────────────────────────────────────
    use_sim_time = LaunchConfiguration('use_sim_time')
    world        = LaunchConfiguration('world')
    x_pose       = LaunchConfiguration('x_pose')
    y_pose       = LaunchConfiguration('y_pose')
    z_pose       = LaunchConfiguration('z_pose')
    launch_rviz  = LaunchConfiguration('launch_rviz')
 
    # ── robot_description ────────────────────────────────────────────────
    # FIX: usar xacro en lugar de 'cat' para leer el URDF.
    # xacro elimina la declaración <?xml encoding="utf-8"?> automáticamente,
    # lo que evita el error de lxml al parsear Unicode con encoding declaration.
    robot_description = ParameterValue(
        Command(['xacro ', urdf_file]),
        value_type=str
    )
 
    # ── Nodos ────────────────────────────────────────────────────────────
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        parameters=[{
            'robot_description': robot_description,
            'use_sim_time': use_sim_time,
        }]
    )
 
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_gazebo_ros, 'launch', 'gazebo.launch.py')
        ),
        launch_arguments={
            'world': world,
            'verbose': 'false',
        }.items()
    )
 
    spawn_robot = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        name='spawn_entity',
        output='screen',
        arguments=[
            '-entity', 'mobile_robot',
            '-topic',  'robot_description',
            '-x', x_pose,
            '-y', y_pose,
            '-z', z_pose,
            '-Y', '1.5708',  # 90° en Z para orientar frente hacia adelante
        ]
    )
 
    rviz2 = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
        arguments=['-d', rviz_file],
        parameters=[{'use_sim_time': use_sim_time}],
        condition=IfCondition(launch_rviz)
    )
 
    return LaunchDescription([
        # Argumentos
        declare_use_sim_time,
        declare_world,
        declare_x,
        declare_y,
        declare_z,
        declare_rviz,
 
        # Inmediatos
        robot_state_publisher,
        gazebo,
 
        # Con delay: esperar que Gazebo inicie
        TimerAction(period=3.0, actions=[spawn_robot]),
        TimerAction(period=4.0, actions=[rviz2]),
    ])
 
