import rclpy
from rclpy.node import Node

class TestNode(Node):
    def __init__(self):
        super().__init__('nodo_nuevo_nombre')
        self.get_logger().info('Test node python has been started.')

def main(args=None):
    rclpy.init(args=args)
    node = TestNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

    