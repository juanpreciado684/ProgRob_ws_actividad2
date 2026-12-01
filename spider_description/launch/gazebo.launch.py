from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, TimerAction
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from launch.substitutions import Command, PathJoinSubstitution

def generate_launch_description():
    pkg_share = FindPackageShare('spider_description')
    # Nombre correcto del puente de Ignition para ROS 2 Humble
    ros_gz_share = FindPackageShare('ros_gz_sim')

    xacro_file = PathJoinSubstitution([pkg_share, 'urdf', 'spider.urdf.xacro'])

    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{'robot_description': Command(['xacro ', xacro_file]), 'use_sim_time': True}]
    )

    # Iniciar Ignition (Gazebo Sim)
    ignition_server = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution([ros_gz_share, 'launch', 'gz_sim.launch.py'])
        ),
        launch_arguments={'gz_args': '-r empty.sdf'}.items()
    )

    # Spawner dinámico para Ignition
    spawn_entity = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=['-topic', 'robot_description', '-name', 'spider', '-z', '0.5'],
        output='screen'
    )

    delayed_spawn = TimerAction(
        period=5.0,
        actions=[spawn_entity]
    )

    return LaunchDescription([
        robot_state_publisher_node,
        ignition_server,
        delayed_spawn
    ])