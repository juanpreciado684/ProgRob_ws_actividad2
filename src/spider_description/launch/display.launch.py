from launch import LaunchDescription
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare
from launch.substitutions import Command, PathJoinSubstitution

def generate_launch_description():
    # Rutas a los paquetes y archivos
    pkg_share = FindPackageShare('spider_description')
    xacro_path = PathJoinSubstitution([pkg_share, 'urdf', 'spider.urdf.xacro'])
    rviz_config = PathJoinSubstitution([pkg_share, 'rviz', 'config.rviz'])

    # Nodo robot_state_publisher: Lee el URDF/Xacro y publica las transformadas tf2
    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{'robot_description': Command(['xacro ', xacro_path])}]
    )

    # Nodo joint_state_publisher_gui: Interfaz grafica con deslizadores
    joint_state_publisher_gui_node = Node(
        package='joint_state_publisher_gui',
        executable='joint_state_publisher_gui'
    )

    # Nodo rviz2: Se ejecuta cargando automaticamente el archivo de configuracion
    rviz2_node = Node(
        package='rviz2',
        executable='rviz2',
        arguments=['-d', rviz_config]
    )

    return LaunchDescription([
        robot_state_publisher_node,
        joint_state_publisher_gui_node,
        rviz2_node
    ])