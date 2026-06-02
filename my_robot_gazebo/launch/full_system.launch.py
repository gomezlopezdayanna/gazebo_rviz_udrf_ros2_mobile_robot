"""
launch/full_system.launch.py
────────────────────────────────────────────────────────────────────────────────
Sistema completo: Gazebo + RViz + Seguidor de línea (opcional).

Argumentos:
  launch_rviz          — true/false  (default: true)
  launch_line_follower — true/false  (default: false)
  x_pose, y_pose, z_pose, use_sim_time

Modos de uso:
  # Solo Gazebo + RViz (teleoperación manual con teleop_custom.py)
  ros2 launch my_robot_gazebo full_system.launch.py

  # Gazebo + RViz + Seguidor de línea autónomo
  ros2 launch my_robot_gazebo full_system.launch.py launch_line_follower:=true

  # Teleoperación (en otra terminal):
  ros2 run my_robot_gazebo teleop_custom
────────────────────────────────────────────────────────────────────────────────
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

    # ── Directorios ──────────────────────────────────────────────────────────
    pkg_gazebo     = get_package_share_directory('my_robot_gazebo')
    pkg_desc       = get_package_share_directory('my_robot_description')
    pkg_gazebo_ros = get_package_share_directory('gazebo_ros')

    # ── Rutas ────────────────────────────────────────────────────────────────
    urdf_file  = os.path.join(pkg_desc,    'urdf',   'robot_gazebo_sensores.urdf')
    world_file = os.path.join(pkg_gazebo,  'worlds', 'robot_world.world')
    rviz_file  = os.path.join(pkg_desc,    'rviz',   'display_full.rviz')

    # Fallback a display.rviz si no existe display_full.rviz
    if not os.path.exists(rviz_file):
        rviz_file = os.path.join(pkg_desc, 'rviz', 'display.rviz')

    # ── Argumentos ───────────────────────────────────────────────────────────
    args = [
        DeclareLaunchArgument('use_sim_time',           default_value='true'),
        DeclareLaunchArgument('world',                  default_value=world_file),
        DeclareLaunchArgument('x_pose',                 default_value='0.0'),
        DeclareLaunchArgument('y_pose',                 default_value='0.0'),
        DeclareLaunchArgument('z_pose',                 default_value='0.05'),
        DeclareLaunchArgument('launch_rviz',            default_value='true'),
        DeclareLaunchArgument('launch_line_follower',   default_value='false',
                              description='Activar seguidor de línea autónomo'),
    ]

    use_sim_time         = LaunchConfiguration('use_sim_time')
    world                = LaunchConfiguration('world')
    x_pose               = LaunchConfiguration('x_pose')
    y_pose               = LaunchConfiguration('y_pose')
    z_pose               = LaunchConfiguration('z_pose')
    launch_rviz          = LaunchConfiguration('launch_rviz')
    launch_line_follower = LaunchConfiguration('launch_line_follower')

    # ── robot_description ────────────────────────────────────────────────────
    robot_description = ParameterValue(
        Command(['xacro ', urdf_file]),
        value_type=str
    )

    # ── Nodos ────────────────────────────────────────────────────────────────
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
            'world':   world,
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
            '-Y', '1.5708',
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

    # Seguidor de línea (sólo si launch_line_follower:=true)
    line_follower = Node(
        package='my_robot_gazebo',
        executable='line_follower_node',
        name='line_follower_node',
        output='screen',
        parameters=[{'use_sim_time': use_sim_time}],
        condition=IfCondition(launch_line_follower)
    )

    return LaunchDescription([
        *args,
        robot_state_publisher,
        gazebo,
        TimerAction(period=3.0, actions=[spawn_robot]),
        TimerAction(period=4.0, actions=[rviz2]),
        TimerAction(period=5.0, actions=[line_follower]),
    ])
