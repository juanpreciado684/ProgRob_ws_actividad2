from setuptools import find_packages, setup
import os
from glob import glob

package_name = 'py_example'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        # El corchete ] que estaba aquí cerraba la lista incorrectamente. Se ha movido al final.
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
    ], # Ahora la lista cierra correctamente aquí
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='juan-pablo',
    maintainer_email='juan-pablo@todo.todo',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'test_node = py_example.test_node:main', # Corregido: decía python_example en lugar de py_example
            'py_publisher_homework= py_example.py_publisher_homework:main',
            'py_subscriber_homework= py_example.py_subscriber_homework:main',
            'hardware_emulator= py_example.hardware_emulator:main',
            'monitor_node= py_example.monitor_node:main',
            'operator_node= py_example.operator_node:main',
        ],
    },
)