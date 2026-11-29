import rclpy
from rclpy.node import Node
from std_msgs.msg import String


class InstrumentRequestNode(Node):

    def __init__(self):
        super().__init__('request_node')

        self.declare_parameter('instrument_name', 'forceps')

        self.publisher_ = self.create_publisher(
            String,
            '/instrument_request',
            10
        )

        self.timer = self.create_timer(5.0, self.publish_request)

        self.get_logger().info('Instrument Request Node started')

    def publish_request(self):
        instrument = self.get_parameter('instrument_name').value

        msg = String()
        msg.data = instrument

        self.publisher_.publish(msg)

        self.get_logger().info(
            f'Instrument requested: {instrument}'
        )


def main(args=None):
    rclpy.init(args=args)

    node = InstrumentRequestNode()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
