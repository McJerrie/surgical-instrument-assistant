import rclpy
from rclpy.node import Node
from std_msgs.msg import String


class TaskManagerNode(Node):

    def __init__(self):
        super().__init__('task_manager_node')

        self.subscription = self.create_subscription(
            String,
            '/instrument_selection',
            self.process_selection,
            10
        )

        self.publisher_ = self.create_publisher(
            String,
            '/task_status',
            10
        )

        self.get_logger().info('Task Manager Node started')

    def process_selection(self, msg):
        response = msg.data.split('|')

        status = response[0]
        instrument = response[1]
        location = response[2]

        task = String()

        if status == 'AVAILABLE':
            task.data = f'ACCEPTED|{instrument}|{location}'

            self.get_logger().info(
                f'TASK ACCEPTED: {instrument} available at {location}'
            )
        else:
            task.data = f'REJECTED|{instrument}|{location}'

            self.get_logger().warning(
                f'TASK REJECTED: {instrument} unavailable'
            )

        self.publisher_.publish(task)


def main(args=None):
    rclpy.init(args=args)

    node = TaskManagerNode()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()