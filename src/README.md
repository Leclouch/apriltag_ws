# 🏷️ ROS 2 Humble AprilTag Grid & Gripper Trigger Workspace

This workspace provides a plug-and-play computer vision pipeline to detect a **3x3 AprilTag Grid** using a camera stream and trigger a Teensy FSM controller command (`31` or `32`) based on the visibility of the grid.

---

## 📂 Workspace Structure

```text
apriltag_ws/
└── src/
    ├── README.md                      # This documentation
    ├── apriltag_ros/                  # Standard CPU-based AprilTag 3 detector node
    │   ├── cfg/tags_36h11.yaml        # Tag sizes, families, and camera settings
    │   └── ...
    └── apriltag_trigger/              # Custom trigger node mapping detections to FSM commands
        ├── apriltag_trigger/
        │   └── trigger_node.py        # Logic for 3x3 Grid -> FSM Command (31 / 32)
        ├── package.xml
        └── setup.py
```

---

## 📐 The 3x3 AprilTag Grid Layout

Instead of tracking a single tag, this node tracks a **3x3 AprilTag Grid** as a single high-reliability visual target. This prevents sudden dropouts if part of the grid is obstructed.

```text
  0   1   2
  3   4   5
  6   7   8
```

### 🧠 Detection & Debounce Logic

* **Grid IDs:** Tag IDs `0` through `8` (standard `36h11` family).
* **Visibility Threshold:** The grid is considered "detected" if **at least 3** of the 9 tags are visible in the frame.
* **Debounce Filter (Anti-Flicker):** chore: remove unused file configurations and associated references
  * **To Grab/Carry (State `31`):** The grid must be missing/obscured for **3 consecutive frames** before command `31` is published.
  * **To Lower/Release (State `32`):** The grid must be visible for **3 consecutive frames** before command `32` is published.
* **State Transition Only:** Commands are *only* published when transitioning between states. This prevents continuous command spam and stops the Teensy buzzer from buzzing non-stop.

---

## 🛠️ Build and Setup

To compile the packages in your workspace, open a terminal in the root directory (`/home/wafdan/workspaces/apriltag_ws`) and run:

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

Launch the trigger node to monitor `/detections` for your **3x3 Grid**:

```bash
ros2 run apriltag_trigger trigger_node
```

*Outputs: Evaluates the grid visibility and publishes command `31` or `32` to `/fsm_command` on state transitions.*

---

## 🔬 Testing Your Setup

### 1. Show the Grid

Open any combination of AprilTag IDs `1` to `9` (standard `36h11` family) on your phone screen or printed paper, and hold them in front of the camera.

### 2. Monitor the FSM Commands

In a separate terminal, echo the FSM command topic to see the output values change dynamically:

```bash
ros2 topic echo /fsm_command
```

* **At least 3 tags visible (for 3 frames):** Publishes `data: 32` (Spear Open Down / Lower and Release)
* **Fewer than 3 tags visible (for 3 frames):** Publishes `data: 31` (Spear Grab Up / Clamp and Carry)

---

## ⚙️ Trigger Node Constants

You can easily customize the node behavior by editing the constants at the top of [trigger_node.py](apriltag_trigger/trigger_node.py):

```python
GRID_TAG_IDS = {1, 2, 3, 4, 5, 6, 7, 8, 9} # Target IDs in the grid
MIN_TAGS_REQUIRED = 3                       # Min tags needed to trigger release
DETECTION_TOPIC = "/detections"             # Input topic of type AprilTagDetectionArray
COMMAND_TOPIC = "/fsm_command"              # Output topic of type Int32
```

---

## 🔍 Troubleshooting & Optimization

### ⚠️ Warning: "The camera is not calibrated!"

If you see a warning about camera calibration, it means your camera info doesn't contain a calibrated camera matrix.

* **Is this a problem?** No! Decoding IDs works perfectly without calibration.
* **How to hide this warning and save CPU?** Edit the tag config file [tags_36h11.yaml](apriltag_ros/cfg/tags_36h11.yaml) and change `pose_estimation_method: "pnp"` on **Line 19** to `pose_estimation_method: ""` (empty string). This disables unnecessary 3D pose calculations and boosts performance.

### 🌓 Detection Failures (No output)

* **Screen Glare:** Glossy smartphone screens reflect overhead lights, reducing contrast. Tilt the screen slightly to avoid glare, or print the tag on matte paper.
* **Autofocus Blurring:** Fixed-focus laptop webcams blur when objects are too close. Keep the AprilTag **0.5m to 1m** away from the lens.
