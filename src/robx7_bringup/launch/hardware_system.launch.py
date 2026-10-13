# Archivo: hardware_system.launch.py
from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        # 1. Inicia el Nodo Emulador de Hardware
        Node(
            package='py_example', # Cambia esto por el nombre real de tu paquete ejecutable
            executable='hardware_emulator',
            name='hardware_emulator',
            output='screen'
        ),
        # 2. Inicia el Nodo Monitor y sobrescribe su parámetro
        Node(
            package='py_example',
            executable='monitor_node',
            name='monitor_node',
            output='screen',
            # Sobrescribe el valor por defecto del parámetro 'umbral_temperatura' pasando el valor 75
            parameters=[
                {'umbral_temperatura': 75}
            ]
        ),
        # 3. Inicia el Nodo Operador
        Node(
            package='py_example',
            executable='operator_node',
            name='operator_node',
            output='screen'
        )
    ])