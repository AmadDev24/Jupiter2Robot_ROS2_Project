"""Entry point: ros2 run jupiterobot2_behavior behavior_tree --ros-args -p tree:=patrol"""
import os
import sys

import py_trees
import py_trees_ros
import rclpy
from ament_index_python.packages import get_package_share_directory
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node

from . import trees
from .locations import LocationBook


def main(args=None):
    rclpy.init(args=args)
    node = Node('jupiter_behavior')

    default_locations = os.path.join(
        get_package_share_directory('jupiterobot2_behavior'), 'config', 'locations.yaml')
    params = {
        'tree': node.declare_parameter('tree', 'voice_delivery').value,
        'locations_file': node.declare_parameter('locations_file', default_locations).value,
        'tick_period_ms': node.declare_parameter('tick_period_ms', 100.0).value,
        'patrol_route': node.declare_parameter(
            'patrol_route', ['kitchen', 'living room', 'bedroom', 'study room']).value,
        'voice_timeout_s': node.declare_parameter('voice_timeout_s', 20.0).value,
        'nav_timeout_s': node.declare_parameter('nav_timeout_s', 180.0).value,
        'battery_min_percent': node.declare_parameter('battery_min_percent', 20.0).value,
        'battery_min_voltage': node.declare_parameter('battery_min_voltage', 11.0).value,
    }

    try:
        book = LocationBook.from_yaml(params['locations_file'])
        root = trees.build(params['tree'], book, **params)
    except (OSError, KeyError, ValueError) as err:
        node.get_logger().fatal(f'Cannot build tree: {err}')
        node.destroy_node()
        rclpy.try_shutdown()
        sys.exit(1)

    node.get_logger().info(
        f"Running tree '{params['tree']}' with locations {book.names()} "
        f"from {params['locations_file']}")
    node.get_logger().info('\n' + py_trees.display.unicode_tree(root))

    tree = py_trees_ros.trees.BehaviourTree(root=root, unicode_tree_debug=False)
    try:
        tree.setup(node=node, timeout=15.0)
    except Exception as err:  # noqa: BLE001 - report any setup failure cleanly
        node.get_logger().fatal(f'Tree setup failed: {err}')
        tree.shutdown()
        rclpy.try_shutdown()
        sys.exit(1)

    tree.tick_tock(period_ms=params['tick_period_ms'])
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        tree.shutdown()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
