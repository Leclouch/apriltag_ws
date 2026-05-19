from setuptools import find_packages, setup

package_name = 'apriltag_trigger'

setup(
    name=package_name,
    version='0.0.1',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='wafdan',
    maintainer_email='wafdan@todo.todo',
    description='ROS 2 Python node to output a trigger state based on AprilTag detection',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'trigger_node = apriltag_trigger.trigger_node:main'
        ],
    },
)
