#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import Int32
from apriltag_msgs.msg import AprilTagDetectionArray

# --- CONFIGURABLE CONSTANTS ---
GRID_TAG_IDS = {0, 1, 2, 3, 4, 5, 6, 7, 8}
MIN_TAGS_REQUIRED = 3
DETECTION_TOPIC = "/detections"
COMMAND_TOPIC = "/fsm_command"

class AprilTagTriggerNode(Node):
    def __init__(self):
        super().__init__('apriltag_trigger_node')
        
        self.get_logger().info("========================================")
        self.get_logger().info("AprilTag Grid Trigger Node Initialized")
        self.get_logger().info(f"Targeting Grid IDs: {sorted(list(GRID_TAG_IDS))}")
        self.get_logger().info(f"Min Tags Required for Detection: {MIN_TAGS_REQUIRED}")
        self.get_logger().info(f"Subscribing to: {DETECTION_TOPIC}")
        self.get_logger().info(f"Publishing FSM commands to: {COMMAND_TOPIC}")
        self.get_logger().info("========================================")
        
        # Create subscriber and publisher
        self.subscription = self.create_subscription(
            AprilTagDetectionArray,
            DETECTION_TOPIC,
            self.detection_callback,
            10
        )
        
        self.publisher = self.create_publisher(
            Int32,
            COMMAND_TOPIC,
            10
        )
        
        # Debounce and State Management Variables
        # Start state is 31 (Close Claw & Lift Arm) matching Teensy's boot idle state
        self.current_state = 31  
        self.consecutive_detected_count = 0
        self.consecutive_missing_count = 0
        
    def detection_callback(self, msg: AprilTagDetectionArray):
        # 1. Count how many detected IDs match our target 3x3 grid
        visible_grid_tags = []
        for detection in msg.detections:
            if detection.id in GRID_TAG_IDS:
                visible_grid_tags.append(detection.id)
                
        tag_count = len(visible_grid_tags)
        
        # 2. Evaluate if grid is considered detected
        is_grid_detected = tag_count >= MIN_TAGS_REQUIRED
        
        # 3. Apply Debounce Logic
        if is_grid_detected:
            self.consecutive_detected_count += 1
            self.consecutive_missing_count = 0  # Reset missing counter
            
            # Print a debug log if we are building up consecutive frames
            if self.current_state != 32 and self.consecutive_detected_count < 3:
                self.get_logger().info(
                    f"Grid detected ({tag_count}/{MIN_TAGS_REQUIRED} tags: {visible_grid_tags}). "
                    f"Debounce progress: {self.consecutive_detected_count}/3 consecutive frames."
                )
                
            # If detected 3 times in a row, trigger state transition
            if self.consecutive_detected_count >= 3:
                if self.current_state != 32:
                    self.current_state = 32
                    self.publish_command(32, f"Grid CONFIRMED (Visible tags: {visible_grid_tags}) -> Lowering arm & opening claw!")
        else:
            self.consecutive_missing_count += 1
            self.consecutive_detected_count = 0  # Reset detected counter
            
            # Print a debug log if we are building up consecutive missing frames
            if self.current_state != 31 and self.consecutive_missing_count < 3:
                self.get_logger().info(
                    f"Grid missing (Only {tag_count}/{MIN_TAGS_REQUIRED} visible tags: {visible_grid_tags}). "
                    f"Debounce progress: {self.consecutive_missing_count}/3 consecutive missing frames."
                )
                
            # If missing 3 times in a row, trigger state transition
            if self.consecutive_missing_count >= 3:
                if self.current_state != 31:
                    self.current_state = 31
                    self.publish_command(31, f"Grid LOST (Visible tags: {visible_grid_tags}) -> Closing claw & lifting arm!")

    def publish_command(self, cmd_value: int, log_reason: str):
        self.get_logger().info(f"🔄 STATE TRANSITION: {log_reason}")
        msg = Int32()
        msg.data = cmd_value
        self.publisher.publish(msg)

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
