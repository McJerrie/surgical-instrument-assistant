import rclpy
from rclpy.node import Node
from std_msgs.msg import String


class InventoryNode(Node):

    def __init__(self):
        super().__init__('inventory_node')

        self.inventory = {
            'forceps': 'Tray A',
            'scissors': 'Tray B',
            'needle_holder': 'Tray C'
        }

        self.subscription = self.create_subscription(
            String,
            '/instrument_request',
            self.check_inventory,
            10
        )

        self.perception_subscription = self.create_subscription(
            String,
            '/instrument_detected',
            self.check_inventory,
            10
        )

        self.publisher_ = self.create_publisher(
            String,
            '/instrument_selection',
            10
        )

        self.get_logger().info('Instrument Inventory Node started')
        self.get_logger().info('Inventory loaded successfully')

    def check_inventory(self, msg):
        instrument = msg.data.strip().lower()
        response = String()

        if instrument in self.inventory:
            location = self.inventory[instrument]
            response.data = f'AVAILABLE|{instrument}|{location}'

            self.get_logger().info(
                f'{instrument} is available at {location}'
            )
        else:
            response.data = f'UNAVAILABLE|{instrument}|Not in inventory'

            self.get_logger().warning(
                f'{instrument} is not available'
            )

        self.publisher_.publish(response)


def main(args=None):
    rclpy.init(args=args)

    node = InventoryNode()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
