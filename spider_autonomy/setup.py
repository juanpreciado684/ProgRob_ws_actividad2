import os
from glob import glob
from setuptools import find_packages, setup

package_name = 'spider_autonomy'

setup(
    name=package_name,
    version='0.0.1',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
    ],
    install_requires=['setuptools'],
    tests_require=['pytest'],
    zip_safe=True,
    maintainer='juan-pablo',
    maintainer_email='juanpreciado684@gmail.com',
    description='Sistema autonomo de percepcion, IA y FSM para robot arana',
    license='MIT',
    entry_points={
        'console_scripts': [
            'perception_node = spider_autonomy.perception_node:main',
            'fsm_planner_node = spider_autonomy.fsm_planner_node:main',
            'evaluate_perception = spider_autonomy.evaluate_perception:main',
        ],
    },
)