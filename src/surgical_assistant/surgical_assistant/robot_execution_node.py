
import time

import rclpy
from rclpy.action import ActionServer, CancelResponse, GoalResponse
from rclpy.node import Node

from surgical_assistant_interfaces.action import DeliverInstrument


class RobotExecutionNode(Node):

    def __init__(self):
        super().__init__('robot_execution_node')

        self.action_server = ActionServer(
            self,
            DeliverInstrument,
            'deliver_instrument',
            execute_callback=self.execute_callback,
            goal_callback=self.goal_callback,
            cancel_callback=self.cancel_callback
        )

        self.get_logger().info(
            'Robot Execution Action Server started'
        )

    def goal_callback(self, goal_request):

        if not goal_request.instrument_name.strip():
            self.get_logger().warning(
                'Rejected: instrument name is empty'
            )
            return GoalResponse.REJECT

        self.get_logger().info(
            f'Delivery request received: '
            f'{goal_request.instrument_name}'
        )

        return GoalResponse.ACCEPT

    def cancel_callback(self, goal_handle):

        self.get_logger().info('Cancellation requested')

        return CancelResponse.ACCEPT

    def execute_callback(self, goal_handle):

        goal = goal_handle.request

        instrument = goal.instrument_name
        pickup = goal.pickup_location
        delivery = goal.delivery_location

        feedback = DeliverInstrument.Feedback()
        result = DeliverInstrument.Result()

        execution_steps = [
            ('Preparing robot for pickup', 20),
            (f'Picking up {instrument} from {pickup}', 40),
            (f'Moving {instrument} to {delivery}', 70),
            (f'Delivering {instrument}', 90),
            ('Delivery completed', 100)
        ]

        self.get_logger().info(
            f'Starting delivery of {instrument}'
        )

        for status, progress in execution_steps:

            if goal_handle.is_cancel_requested:
                goal_handle.canceled()

                result.success = False
                result.message = 'Delivery cancelled'

                self.get_logger().warning(
                    f'Delivery cancelled: {instrument}'
                )

                return result

            feedback.current_status = status
            feedback.progress = progress

            goal_handle.publish_feedback(feedback)

            self.get_logger().info(
                f'{status} ({progress}%)'
            )

            time.sleep(2.0)

        goal_handle.succeed()

        result.success = True
        result.message = (
            f'{instrument} successfully delivered to {delivery}'
        )

        self.get_logger().info(result.message)

        return result


def main(args=None):

    rclpy.init(args=args)

    node = RobotExecutionNode()

    try:
        rclpy.spin(node)

    except KeyboardInterrupt:
        pass

    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
