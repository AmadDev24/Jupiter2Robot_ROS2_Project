from setuptools import find_packages, setup

package_name = 'jupiterobot2_experiments'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='ubuntu',
    maintainer_email='ululazmisarif@gmail.com',
    description='Experiment logging (trial results, CPU, RAM) for Jupiter Robot 2.',
    license='Apache-2.0',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'trial_logger = jupiterobot2_experiments.trial_logger:main',
        ],
    },
)
