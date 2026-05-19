# 🏷️ ROS 2 Humble AprilTag & Gripper Trigger Workspace

This workspace provides a plug-and-play computer vision pipeline to detect **AprilTags** using a camera stream and trigger a gripper state output (`1` for Release, `0` for Ready) based on the visibility of **Tag ID 9**.

---

## 📂 Workspace Structure

```text
apriltag_ws/
└── src/
    ├── README.md                      # This documentation
    ├── apriltag_ros/                  # Standard CPU-based AprilTag 3 detector node
    │   ├── cfg/tags_36h11.yaml        # Tag sizes, families, and camera settings
    │   └── ...
    └── apriltag_trigger/              # Custom trigger node mapping detections to commands
        ├── apriltag_trigger/
        │   └── trigger_node.py        # Logic for ID 9 -> Gripper Command (1/0)
        ├── package.xml
        └── setup.py
```

---

## 🛠️ Build and Setup

To compile the packages in your workspace, open a terminal in your workspace root directory (e.g. `~/apriltag_ws`) and run:

```bash
# 1. Update and install missing ROS dependencies
rosdep update
rosdep install --from-paths src --ignore-src -r -y

# 2. Build the workspace packages
colcon build --symlink-install

# 3. Source the environment (do this in every new terminal)
source install/setup.bash
```

---

## 🚀 Running the Pipeline (Step-by-Step)

Follow these steps in order, running each command in a new terminal with the workspace sourced (`source install/setup.bash`):

### 1️⃣ Start the Camera Node
Launch a camera driver (e.g., standard laptop webcam via `usb_cam` or RealSense D435i):
```bash
ros2 run usb_cam usb_cam_node_exe
```
> [!NOTE]
> This node typically publishes images to `/image_raw` and camera metadata to `/camera_info`.

### 2️⃣ Run the AprilTag Detector Node
Start the detector node, passing the configuration file and remapping the inputs to match your camera stream topics:
```bash
ros2 run apriltag_ros apriltag_node \
  --ros-args \
  --params-file src/apriltag_ros/cfg/tags_36h11.yaml \
  -r image_rect:=/image_raw \
  -r camera_info:=/camera_info
```
*Outputs: Publishes detection coordinates and metadata to `/detections` and transforms to `/tf`.*

### 3️⃣ Run the Custom Trigger Node
Launch the trigger node to monitor `/detections` for **Tag ID 9**:
```bash
ros2 run apriltag_trigger trigger_node
```
*Outputs: Evaluates the camera feed and publishes `1` or `0` states to `/gripper_command`.*

---

## 🔬 Testing Your Setup

### 1. Show the Tag
Open this digital **[AprilTag 36h11 ID 9 (Image)](https://raw.githubusercontent.com/ChristianRauch/apriltag_ros/master/apriltag_ros/test/tag36h11_9.png)** on your phone or tablet screen and hold it in front of your camera.

### 2. Monitor the Gripper Commands
In a separate terminal, echo the gripper topic to see the output values change dynamically:
```bash
ros2 topic echo /gripper_command
```

*   **Tag ID 9 visible:** Prints `data: 1` (RELEASE)
*   **Tag ID 9 hidden:** Prints `data: 0` (READY)

---

## ⚙️ Trigger Node Configuration

The `apriltag_trigger` node is highly dynamic. You can override any of these parameters from the command line without modifying the code:

| Parameter | Type | Default Value | Description |
| :--- | :--- | :--- | :--- |
| `target_id` | `int` | `9` | The AprilTag ID that triggers the gripper release state. |
| `detection_topic` | `string` | `/detections` | Input topic containing AprilTag detections. |
| `trigger_topic` | `string` | `/gripper_command` | Output topic for gripper command (1 = Release, 0 = Ready). |

### Example Custom Invocation:
To track **Tag ID 4** and output to a custom topic called `/robot/gripper`:
```bash
ros2 run apriltag_trigger trigger_node --ros-args -p target_id:=4 -p trigger_topic:=/robot/gripper
```

---

## 🔍 Troubleshooting & Optimization

### ⚠️ Warning: "The camera is not calibrated!"
If you see a warning about camera calibration, it means your camera info doesn't contain a calibrated camera matrix. 
*   **Is this a problem?** No! Decoding IDs works perfectly without calibration.
*   **How to hide this warning and save CPU?** Edit the tag config file [tags_36h11.yaml](apriltag_ros/cfg/tags_36h11.yaml) and change `pose_estimation_method: "pnp"` on **Line 19** to `pose_estimation_method: ""` (empty string). This disables unnecessary 3D pose calculations and boosts performance.

### 🌓 Detection Failures (No output)
*   **Screen Glare:** Glossy smartphone screens reflect overhead lights, reducing contrast. Tilt the screen slightly to avoid glare, or print the tag on matte paper.
*   **Autofocus Blurring:** Fixed-focus laptop webcams blur when objects are too close. Keep the AprilTag **0.5m to 1m** away from the lens.
