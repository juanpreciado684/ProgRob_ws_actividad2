"""Lanza TODO el sistema: Gazebo + mundo, robot, bridge, TF de la camara, percepcion, FSM y RViz.

    ros2 launch spider_autonomy spider_full_system.launch.py
    ros2 launch spider_autonomy spider_full_system.launch.py record_bag:=true bag_name:=corrida_1
    ros2 launch spider_autonomy spider_full_system.launch.py capture_dataset:=true
"""
import os

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess, IncludeLaunchDescription, TimerAction
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare

from spider_autonomy import scenario as sc

BAG_TOPICS = [
    '/tf', '/tf_static', '/clock', '/odom', '/cmd_vel', '/joint_states',
    '/overhead_camera/image_raw', '/overhead_camera/camera_info', '/perception/debug_image',
    '/detected_objects_markers', '/fsm_state_marker', '/planned_path', '/occupancy_grid',
]


def generate_launch_description():
    desc_pkg = FindPackageShare('spider_description')
    ros_gz_pkg = FindPackageShare('ros_gz_sim')

    xacro_file = PathJoinSubstitution([desc_pkg, 'urdf', 'spider.urdf.xacro'])
    world_file = PathJoinSubstitution([desc_pkg, 'worlds', 'spider_world.sdf'])
    bridge_config = PathJoinSubstitution([desc_pkg, 'config', 'bridge.yaml'])

    results_dir = LaunchConfiguration('results_dir')
    args = [
        DeclareLaunchArgument('results_dir', default_value=os.path.expanduser('~/spider_results'),
                              description='Carpeta de reportes, metricas y rosbag'),
        DeclareLaunchArgument('record_bag', default_value='false',
                              description='true: graba un rosbag de la corrida en results_dir/bag_name'),
        DeclareLaunchArgument('bag_name', default_value='corrida_completa'),
        DeclareLaunchArgument('capture_dataset', default_value='false',
                              description='true: guarda muestras de color de Gazebo para la IA'),
        DeclareLaunchArgument('arrival_radius', default_value='0.85'),
    ]

    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{
            'robot_description': ParameterValue(Command(['xacro ', xacro_file]), value_type=str),
            'use_sim_time': True
        }],
        output='screen'
    )

    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution([ros_gz_pkg, 'launch', 'gz_sim.launch.py'])
        ),
        launch_arguments={'gz_args': ['-r ', world_file]}.items()
    )

    spawn_spider = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=['-topic', 'robot_description', '-name', 'spider',
                   '-x', str(sc.BASE[0]), '-y', str(sc.BASE[1]), '-z', '0.35'],
        output='screen'
    )

    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        parameters=[{'config_file': bridge_config, 'use_sim_time': True}],
        output='screen'
    )

    # Calibracion extrinseca de la camara cenital en el arbol TF (odom -> marco optico)
    roll, pitch, yaw = sc.CAM_RPY
    overhead_tf = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        arguments=['--x', str(sc.CAM_X), '--y', str(sc.CAM_Y), '--z', str(sc.CAM_Z),
                   '--roll', str(roll), '--pitch', str(pitch), '--yaw', str(yaw),
                   '--frame-id', 'odom', '--child-frame-id', sc.CAM_FRAME],
        output='screen'
    )

    rviz = Node(
        package='rviz2',
        executable='rviz2',
        arguments=['-d', PathJoinSubstitution([desc_pkg, 'rviz', 'spider.rviz'])],
        parameters=[{'use_sim_time': True}],
        output='screen'
    )

    perception_node = Node(
        package='spider_autonomy',
        executable='perception_node',
        parameters=[{'use_sim_time': True, 'results_dir': results_dir,
                     'capture_dataset': ParameterValue(LaunchConfiguration('capture_dataset'), value_type=bool)}],
        output='screen'
    )

    fsm_node = Node(
        package='spider_autonomy',
        executable='fsm_planner_node',
        parameters=[{'use_sim_time': True, 'results_dir': results_dir,
                     'arrival_radius': ParameterValue(LaunchConfiguration('arrival_radius'), value_type=float)}],
        output='screen'
    )

    record = ExecuteProcess(
        cmd=['ros2', 'bag', 'record', '-o', PathJoinSubstitution([results_dir, LaunchConfiguration('bag_name')])]
        + BAG_TOPICS,
        condition=IfCondition(LaunchConfiguration('record_bag')),
        output='screen'
    )

    return LaunchDescription(args + [
        robot_state_publisher,
        gazebo,
        bridge,
        overhead_tf,
        record,
        TimerAction(period=5.0, actions=[spawn_spider]),
        TimerAction(period=8.0, actions=[perception_node, fsm_node]),
        TimerAction(period=10.0, actions=[rviz]),
    ])
