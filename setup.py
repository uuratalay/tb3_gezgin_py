import os
from glob import glob
from setuptools import find_packages, setup

package_name = 'tb3_gezgin_py'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'config'), glob('config/*.yaml')),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
        (os.path.join('share', package_name, 'maps'), glob('maps/*')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Ogrenci',
    maintainer_email='ogrenci@example.com',
    description='ROS 2 TurtleBot3 odev: haritada bes noktaya gezinme (nav2)',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'gezgin = tb3_gezgin_py.gezgin:main',
        ],
    },
)
