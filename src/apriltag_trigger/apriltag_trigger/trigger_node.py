#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import Int32
from apriltag_msgs.msg import AprilTagDetectionArray

class AprilTagTriggerNode(Node):
    def __init__(self):
        super().__init__('apriltag_trigger_node')
        
        # Declare parameters for target ID and topics so they can be easily customized if needed
        self.declare_parameter('target_id', 9)
        self.declare_parameter('detection_topic', '/detections')
        self.declare_parameter('trigger_topic', '/gripper_command')
        
        # Retrieve values
        self.target_id = self.get_parameter('target_id').get_parameter_value().integer_value
        detection_topic = self.get_parameter('detection_topic').get_parameter_value().string_value
        trigger_topic = self.get_parameter('trigger_topic').get_parameter_value().string_value
        
        self.get_logger().info(f"Targeting AprilTag ID: {self.target_id}")
        self.get_logger().info(f"Subscribing to: {detection_topic}")
        self.get_logger().info(f"Publishing trigger output to: {trigger_topic}")
        
        # Create subscriber and publisher
        self.subscription = self.create_subscription(
            AprilTagDetectionArray,
            detection_topic,
            self.detection_callback,
            10
        )
        
        self.publisher = self.create_publisher(
            Int32,
            trigger_topic,
            10
        )
        
        # Maintain state to print beautiful logs on state change
        self.last_state = -1  # Initialize to an invalid state so first message is logged
        
    def detection_callback(self, msg: AprilTagDetectionArray):
        # Check if target ID is present in the list of detections
        detected = False
        for detection in msg.detections:
            if detection.id == self.target_id:
                detected = True
                break
                
        # State: 1 for release (detected), 0 for ready (not detected)
        current_state = 1 if detected else 0
        
        # Publish current state
        state_msg = Int32()
        state_msg.data = current_state
        self.publisher.publish(state_msg)
        
        # Log when the state transitions
        if current_state != self.last_state:
            if current_state == 1:
                self.get_logger().info(f"Tag ID {self.target_id} DETECTED -> Publishing 1 (RELEASE)")
            else:
                self.get_logger().info(f"Tag ID {self.target_id} NOT DETECTED -> Publishing 0 (READY)")
            self.last_state = current_state

def main(args=None):
    rclpy.init(args=args)
    node = AprilTagTriggerNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
