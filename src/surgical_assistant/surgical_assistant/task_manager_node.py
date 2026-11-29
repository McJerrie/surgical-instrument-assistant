
import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from std_msgs.msg import String

from surgical_assistant_interfaces.action import DeliverInstrument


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

        self.action_client = ActionClient(
            self,
            DeliverInstrument,
            'deliver_instrument'
        )

        self.delivery_in_progress = False

        self.get_logger().info('Task Manager Node started')

    def publish_status(self, status):
        msg = String()
        msg.data = status
        self.publisher_.publish(msg)

    def process_selection(self, msg):

        response = msg.data.split('|', 2)

        if len(response) != 3:
            self.get_logger().warning(
                f'Invalid instrument selection: {msg.data}'
            )
            return

        status, instrument, location = response

        if status != 'AVAILABLE':
            self.publish_status(
                f'REJECTED|{instrument}|{location}'
            )

            self.get_logger().warning(
                f'TASK REJECTED: {instrument} unavailable'
            )
            return

        if self.delivery_in_progress:
            self.get_logger().warning(
                'Another instrument delivery is already in progress'
            )
            return

        self.get_logger().info(
            f'TASK ACCEPTED: {instrument} available at {location}'
        )

        self.publish_status(
            f'ACCEPTED|{instrument}|{location}'
        )

        if not self.action_client.wait_for_server(timeout_sec=0.5):
            self.get_logger().error(
                'Robot Action Server is unavailable'
            )
            self.publish_status(
                f'DELIVERY_FAILED|{instrument}|Action Server unavailable'
            )
            return

        goal = DeliverInstrument.Goal()
        goal.instrument_name = instrument
        goal.pickup_location = location
        goal.delivery_location = 'Surgical Workstation'

        self.delivery_in_progress = True

        self.get_logger().info(
            f'Sending delivery goal for {instrument}'
        )

        future = self.action_client.send_goal_async(
            goal,
            feedback_callback=self.feedback_callback
        )

        future.add_done_callback(self.goal_response_callback)

    def goal_response_callback(self, future):

        try:
            goal_handle = future.result()

            if not goal_handle.accepted:
                self.get_logger().error(
                    'Robot rejected the delivery goal'
                )
                self.delivery_in_progress = False
                return

            self.get_logger().info(
                'Robot accepted the delivery goal'
            )

            result_future = goal_handle.get_result_async()
            result_future.add_done_callback(
                self.result_callback
            )

        except Exception as error:
            self.get_logger().error(
                f'Goal response error: {error}'
            )
            self.delivery_in_progress = False

    def feedback_callback(self, feedback_message):

        feedback = feedback_message.feedback

        self.get_logger().info(
            f'Robot status: {feedback.current_status} '
            f'| Progress: {feedback.progress}%'
        )

    def result_callback(self, future):

        try:
            response = future.result()
            result = response.result

            if result.success:
                self.get_logger().info(
                    f'DELIVERY SUCCESSFUL: {result.message}'
                )

                self.publish_status(
                    f'DELIVERED|{result.message}'
                )

            else:
                self.get_logger().error(
                    f'DELIVERY FAILED: {result.message}'
                )

                self.publish_status(
                    f'DELIVERY_FAILED|{result.message}'
                )

        except Exception as error:
            self.get_logger().error(
                f'Delivery result error: {error}'
            )

        finally:
            self.delivery_in_progress = False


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
