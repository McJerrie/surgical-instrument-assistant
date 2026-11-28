
import os

import cv2
import rclpy
from rclpy.node import Node
from std_msgs.msg import String


class InstrumentPerceptionNode(Node):

    def __init__(self):
        super().__init__('instrument_perception_node')

        self.publisher_ = self.create_publisher(
            String,
            '/instrument_detected',
            10
        )

        self.declare_parameter('image_path', '')
        self.declare_parameter(
            'reference_dir',
            os.path.expanduser(
                '~/surgical_robot_ws/test_images'
            )
        )

        self.orb = cv2.ORB_create(nfeatures=1000)

        self.get_logger().info(
            'Instrument Perception Node started'
        )

    def extract_features(self, image_path):

        image = cv2.imread(image_path)

        if image is None:
            return None

        gray = cv2.cvtColor(
            image,
            cv2.COLOR_BGR2GRAY
        )

        keypoints, descriptors = self.orb.detectAndCompute(
            gray,
            None
        )

        return descriptors

    def classify_instrument(self, image_path, reference_dir):

        input_descriptors = self.extract_features(image_path)

        if input_descriptors is None:
            self.get_logger().error(
                'Unable to load input image'
            )
            return 'UNKNOWN'

        if len(input_descriptors) == 0:
            return 'UNKNOWN'

        reference_images = {
            'FORCEPS': 'forceps.jpg',
            'SCISSORS': 'scissors.jpg',
            'NEEDLE_HOLDER': 'needle_holder.jpg'
        }

        matcher = cv2.BFMatcher(
            cv2.NORM_HAMMING,
            crossCheck=True
        )

        scores = {}

        for instrument, filename in reference_images.items():

            reference_path = os.path.join(
                reference_dir,
                filename
            )

            reference_descriptors = self.extract_features(
                reference_path
            )

            if reference_descriptors is None:
                self.get_logger().warning(
                    f'Cannot read reference: {filename}'
                )
                continue

            if len(reference_descriptors) == 0:
                continue

            matches = matcher.match(
                input_descriptors,
                reference_descriptors
            )

            good_matches = [
                match for match in matches
                if match.distance < 50
            ]

            scores[instrument] = len(good_matches)

        if not scores:
            return 'UNKNOWN'

        best_match = max(scores, key=scores.get)
        best_score = scores[best_match]

        self.get_logger().info(
            f'Classification scores: {scores}'
        )

        if best_score < 8:
            return 'UNKNOWN'

        return best_match

    def detect_instrument(self, image_path, reference_dir):

        result = self.classify_instrument(
            image_path,
            reference_dir
        )

        msg = String()
        msg.data = result

        self.publisher_.publish(msg)

        self.get_logger().info(
            f'Identified instrument: {result}'
        )


def main(args=None):

    rclpy.init(args=args)

    node = InstrumentPerceptionNode()

    image_path = node.get_parameter(
        'image_path'
    ).value

    reference_dir = node.get_parameter(
        'reference_dir'
    ).value

    if image_path:
        node.timer = node.create_timer(
            2.0,
            lambda: node.detect_instrument(
                image_path,
                reference_dir
            )
        )

        node.get_logger().info(
            'Continuous instrument perception enabled'
        )

        try:
            rclpy.spin(node)
        except KeyboardInterrupt:
            pass

    else:
        node.get_logger().warning(
            'No input image supplied'
        )

    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
