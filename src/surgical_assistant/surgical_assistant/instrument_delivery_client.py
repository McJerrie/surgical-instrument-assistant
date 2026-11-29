
import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node

from surgical_assistant_interfaces.action import DeliverInstrument


class InstrumentDeliveryClient(Node):

    def __init__(self):
        super().__init__('instrument_delivery_client')

        self.action_client = ActionClient(
            self,
            DeliverInstrument,
            'deliver_instrument'
        )

        self.get_logger().info(
            'Instrument Delivery Action Client started'
        )

    def send_delivery_request(self):

        self.get_logger().info(
            'Waiting for robot Action Server...'
        )

        self.action_client.wait_for_server()

        goal = DeliverInstrument.Goal()

        goal.instrument_name = 'forceps'
        goal.pickup_location = 'Tray A'
        goal.delivery_location = 'Surgical Workstation'

        self.get_logger().info(
            'Sending delivery request for forceps'
        )

        goal_future = self.action_client.send_goal_async(
            goal,
            feedback_callback=self.feedback_callback
        )

        rclpy.spin_until_future_complete(
            self,
            goal_future
        )

        goal_handle = goal_future.result()

        if not goal_handle.accepted:
            self.get_logger().error(
                'Robot rejected the delivery request'
            )
            return

        self.get_logger().info(
            'Delivery request accepted by robot'
        )

        result_future = goal_handle.get_result_async()

        rclpy.spin_until_future_complete(
            self,
            result_future
        )

        result = result_future.result().result

        if result.success:
            self.get_logger().info(
                f'DELIVERY SUCCESSFUL: {result.message}'
            )
        else:
            self.get_logger().error(
                f'DELIVERY FAILED: {result.message}'
            )

    def feedback_callback(self, feedback_message):

        feedback = feedback_message.feedback

        self.get_logger().info(
            f'Robot status: {feedback.current_status} '
            f'| Progress: {feedback.progress}%'
        )


def main(args=None):

    rclpy.init(args=args)

    node = InstrumentDeliveryClient()

    try:
        node.send_delivery_request()

    except KeyboardInterrupt:
        pass

    finally:
        node.destroy_node()

        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
