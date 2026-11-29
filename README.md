# ROS 2-Based Cognitive Assistant Robot for Surgical Instrument Management

A ROS 2-based software prototype for surgical instrument recognition, inventory verification, task coordination, and simulated instrument delivery.

## 1. Project Overview

This project implements a modular robotic assistance prototype designed to demonstrate how a cognitive assistant system could support surgical instrument management during interventional procedures.

The system integrates computer vision, instrument inventory management, task coordination, and action-based robot execution using the Robot Operating System 2 (ROS 2).

A user-requested or visually recognised surgical instrument is checked against a predefined inventory. If available, the task manager initiates a simulated delivery task through a custom ROS 2 action interface. The execution node provides progress feedback and reports the delivery outcome.

The current implementation is a software-based proof of concept. It does not control a physical robot or perform actual surgical instrument handling.

## 2. System Architecture

The prototype consists of the following components:

1. **Instrument Request Node:** Publishes instrument requests.
2. **Instrument Perception Node:** Uses OpenCV ORB feature matching to recognise supported instruments from reference images.
3. **Inventory Node:** Checks instrument availability and associates instruments with predefined storage locations.
4. **Task Manager Node:** Coordinates instrument selection, validates task status, and initiates delivery actions.
5. **Robot Execution Node:** Implements a ROS 2 action server that simulates instrument pickup and delivery.
6. **Instrument Delivery Client:** Provides a standalone action client for testing the delivery interface.

### ROS 2 Node Architecture

The following diagram illustrates the communication architecture and the interaction between the perception, inventory, task management and robot execution components.

```mermaid
flowchart TD
    A["Instrument Request Node"] -->|"/instrument_request"| C["Inventory Node"]

    B["Instrument Perception Node<br/>OpenCV ORB"] -->|"/instrument_detected"| C

    C -->|"/instrument_selection"| D["Task Manager Node"]

    D -->|"/task_status"| E["Task Status Monitoring"]

    D -->|"ROS 2 Action Goal<br/>/deliver_instrument"| F["Robot Execution Node<br/>Action Server"]

    F -->|"Feedback and Result"| D

    G["Standalone Instrument Delivery Client"] -.->|"Test Action Goal"| F
```

### Processing workflow

Instrument image → Visual recognition → Inventory verification → Task acceptance/rejection → Action-based delivery simulation → Feedback and result reporting.

## 3. Technologies Used

- ROS 2 Lyrical
- Python
- OpenCV 4.10.0
- ORB feature detection and matching
- ROS 2 topics, publishers and subscribers
- ROS 2 custom action interfaces
- Ubuntu 26.04 LTS
- Visual Studio Code with WSL2

## 4. Supported Surgical Instruments

The current prototype recognises three instrument categories:

| Instrument | Inventory location |
|---|---|
| Forceps | Tray A |
| Scissors | Tray B |
| Needle holder | Tray C |

The inventory is predefined within the software. Instruments not included in the inventory, such as a scalpel, are rejected when reported as unavailable.

## 5. Computer Vision Implementation

Instrument recognition is implemented using OpenCV's Oriented FAST and Rotated BRIEF (ORB) feature detection and description algorithm.

The perception node:

- Loads reference images for the supported instruments.
- Extracts ORB features and descriptors.
- Compares input images against the reference descriptors using a brute-force matcher with Hamming distance.
- Counts good feature matches using a distance threshold of 50.
- Selects the instrument with the highest matching score.
- Reports `UNKNOWN` when the best matching score is below the configured threshold of 8.

The current implementation uses static test images and periodic image processing. It does not use a trained machine-learning or deep-learning model.

## System Demonstration

### Instrument Recognition

The perception node uses OpenCV ORB feature matching to identify surgical instruments from reference images.

![Forceps recognition using OpenCV](docs/images/perception-forceps.png)

*Figure 1: Successful recognition of a forceps instrument.*


### Simulated Instrument Delivery

The ROS 2 task manager sends a delivery goal to the robot execution action server. The server provides execution feedback and reports the final delivery result.

![Simulated instrument delivery](docs/images/delivery-success.png)

*Figure 2: Successful simulated instrument delivery with execution feedback.*


### Software Testing

The ROS 2 packages were built successfully, and the automated test suite completed with no failures.

![ROS 2 test results](docs/images/test-results.png)

*Figure 3: Automated test summary showing five tests, zero errors, zero failures and one skipped test.*


## 6. ROS 2 Communication Architecture

### Topics

| Topic | Purpose |
|---|---|
| `/instrument_request` | Publishes instrument requests |
| `/instrument_detected` | Publishes recognised instrument categories |
| `/instrument_selection` | Reports inventory availability and location |
| `/task_status` | Reports task acceptance, rejection and delivery outcomes |

### Custom action interface

The project defines a custom action:

`DeliverInstrument.action`

**Goal:**
- Instrument name
- Pickup location
- Delivery location

**Result:**
- Success status
- Delivery message

**Feedback:**
- Current execution status
- Progress percentage

The action server exposes the action endpoint:

`/deliver_instrument`

The simulated execution consists of preparation, pickup, movement, delivery and completion stages, with progress feedback provided to the action client.

## 7. Project Structure

```text
surgical_robot_ws/
│
├── README.md
├── .gitignore
├── test_images/
│   ├── forceps.jpg
│   ├── scissors.jpg
│   └── needle_holder.jpg
│
└── src/
    ├── surgical_assistant/
    │   ├── package.xml
    │   ├── setup.py
    │   ├── setup.cfg
    │   └── surgical_assistant/
    │       ├── request_node.py
    │       ├── inventory_node.py
    │       ├── task_manager_node.py
    │       ├── instrument_perception_node.py
    │       ├── robot_execution_node.py
    │       └── instrument_delivery_client.py
    │
    └── surgical_assistant_interfaces/
        ├── CMakeLists.txt
        ├── package.xml
        └── action/
            └── DeliverInstrument.action
```

## 8. Installation and Setup

### Prerequisites

- Ubuntu 26.04 LTS
- ROS 2 Lyrical
- Python 3
- OpenCV
- colcon build tools

Install the required ROS 2 and OpenCV dependencies if they are not already available.

### Clone the repository

```bash
git clone https://github.com/McJerrie/surgical-instrument-assistant.git
cd surgical-instrument-assistant
```

### Build the workspace

```bash
colcon build --symlink-install
```

### Source the workspace

```bash
source /opt/ros/lyrical/setup.bash
source install/setup.bash
```

## 9. Running the System

Open separate terminals for the different ROS 2 nodes. Source the ROS 2 environment and workspace in each terminal.

### Terminal 1: Robot execution node

```bash
ros2 run surgical_assistant robot_execution_node
```

### Terminal 2: Task manager node

```bash
ros2 run surgical_assistant task_manager_node
```

### Terminal 3: Inventory node

```bash
ros2 run surgical_assistant inventory_node
```

### Terminal 4: Instrument perception node

For forceps:

```bash
ros2 run surgical_assistant instrument_perception_node --ros-args -p image_path:=$HOME/surgical_robot_ws/test_images/forceps.jpg
```

For scissors:

```bash
ros2 run surgical_assistant instrument_perception_node --ros-args -p image_path:=$HOME/surgical_robot_ws/test_images/scissors.jpg
```

For needle holder:

```bash
ros2 run surgical_assistant instrument_perception_node --ros-args -p image_path:=$HOME/surgical_robot_ws/test_images/needle_holder.jpg
```

The perception node periodically processes the selected image and publishes its recognition result. For controlled testing, stop the perception node after one successful delivery to prevent repeated delivery requests.

## 10. Testing and Validation

The prototype was tested through individual node tests and integrated ROS 2 communication tests.

The following behaviours were verified:

- Recognition of forceps, scissors and needle holder using their corresponding reference images.
- Correct inventory location assignment.
- Acceptance of available instrument requests.
- Rejection of unavailable instrument requests.
- Successful action-goal execution and simulated delivery.
- Progress feedback during simulated execution.
- Detection and reporting of action-server unavailability.
- Publication of `DELIVERY_FAILED` status when the action server is unavailable.

### Automated test results

The final automated test run produced:

| Test metric | Result |
|---|---:|
| Tests | 5 |
| Errors | 0 |
| Failures | 0 |
| Skipped | 1 |

The workspace also rebuilt successfully using `colcon build --symlink-install`.

To run the tests:

```bash
colcon test
colcon test-result --verbose
```

## 11. Current Limitations

The current implementation is an initial software prototype. Its limitations include:

- Instrument recognition relies on ORB feature matching rather than a trained deep-learning model.
- The current recognition tests use the same reference images as the input images; independent validation on unseen images has not yet been conducted.
- Perception uses static images rather than a live camera stream.
- Inventory records and instrument locations are predefined.
- Robot execution is simulated through ROS 2 actions; no physical manipulator, Gazebo simulation or MoveIt 2 motion planning is implemented.
- Delivery is performed to a fixed destination, the Surgical Workstation.
- The prototype has not been validated in a clinical environment.

These limitations define the scope of the current proof of concept rather than claims of clinical readiness.

## 12. Future Development

Potential extensions include:

- Training and evaluating deep-learning-based surgical instrument detection models.
- Integrating live camera input and real-time perception.
- Developing a dynamic instrument inventory database.
- Integrating Gazebo and MoveIt 2 for robotic manipulation simulation.
- Implementing motion planning and collision avoidance.
- Investigating intelligent task prioritisation and adaptive decision-making.
- Evaluating the system using independent datasets and more extensive performance metrics.

## 13. Repository

GitHub: https://github.com/McJerrie/surgical-instrument-assistant

## 14. Project Scope

This project demonstrates the integration of computer vision, ROS 2 communication, task coordination and action-based execution within a modular robotic assistance architecture.

It is intended as a foundation for further research into intelligent robotic assistance and human-robot interaction in surgical environments.

**Author:** Noah Olorunmotito  
**Project:** ROS 2-Based Cognitive Assistant Robot for Surgical Instrument Management