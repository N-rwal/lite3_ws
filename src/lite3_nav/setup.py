from setuptools import find_packages, setup
from glob import glob

package_name = 'lite3_nav'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/lite3_nav/launch', glob('launch/*.py')),
        ('share/lite3_nav/config', glob('config/*.yaml')),
        ('share/lite3_nav/map', glob('map/*'))


    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='vuk',
    maintainer_email='liviuvalache@hotmail.com',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'heartbeat = lite3_nav.heartbeat:main',
            'scan_angle_filter = lite3_nav.scan_angle_filter:main',
            'sequential_nav = lite3_nav.sequential_nav:main',
        ],
    },
)
