from setuptools import find_packages, setup

package_name = 'surgical_assistant'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    package_data={'': ['py.typed']},
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='noah',
    maintainer_email='noah@todo.todo',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'request_node = surgical_assistant.request_node:main',
            'inventory_node = surgical_assistant.inventory_node:main',
            'task_manager_node = surgical_assistant.task_manager_node:main',
            'instrument_perception_node = surgical_assistant.instrument_perception_node:main',
            'robot_execution_node = surgical_assistant.robot_execution_node:main',
            'instrument_delivery_client = surgical_assistant.instrument_delivery_client:main',
        ],
    },
)
