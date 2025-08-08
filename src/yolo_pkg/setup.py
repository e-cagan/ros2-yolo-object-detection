from setuptools import find_packages, setup

package_name = 'yolo_pkg'

setup(
    name=package_name,
    version='0.0.1',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools', 'ultralytics', 'torch', 'opencv-python'],
    zip_safe=True,
    maintainer='cagan',
    maintainer_email='emincaganapaydin@gmail.com',
    description='YOLO ile gstreamer görüntü işleme.',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'flight_control_node = yolo_pkg.flight_control_node:main',
            'detector_node = yolo_pkg.detector_node:main'
        ],
    },
)
