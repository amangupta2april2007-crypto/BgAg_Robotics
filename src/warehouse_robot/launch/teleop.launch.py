from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    # Starts teleop_twist_keyboard to control the robot via the cmd_vel topic.
    # Note: For this node to capture keyboard input, it must run in the active terminal.
    # Alternatively, you can run: ros2 run teleop_twist_keyboard teleop_twist_keyboard
    teleop = Node(
        package='teleop_twist_keyboard',
        executable='teleop_twist_keyboard',
        name='teleop',
        output='screen',
        remappings=[('/cmd_vel', '/cmd_vel')]
    )
    return LaunchDescription([teleop])
