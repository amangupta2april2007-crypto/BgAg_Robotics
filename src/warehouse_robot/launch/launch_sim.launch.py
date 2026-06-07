import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, DeclareLaunchArgument
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

def generate_launch_description():
    # Package path
    pkg_path = get_package_share_directory('warehouse_robot')
    
    # 1. Include Robot State Publisher (rsp.launch.py)
    # This node compiles Xacro and publishes the /robot_description topic.
    # It must be run with use_sim_time:=true so it synchronizes with the Gazebo clock.
    rsp = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(pkg_path, 'launch', 'rsp.launch.py')
        ),
        launch_arguments={'use_sim_time': 'true'}.items()
    )
    
    # 2. Gazebo Simulation
    # Launch Gazebo Fortress (ros_gz_sim) with our custom warehouse world.
    # The "-r" option starts the simulation running immediately (no need to press play).
    world_file = os.path.join(pkg_path, 'worlds', 'warehouse.world')
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(get_package_share_directory('ros_gz_sim'), 'launch', 'gz_sim.launch.py')
        ),
        launch_arguments={'gz_args': f'-r {world_file}'}.items()
    )
    
    # 3. Spawn Robot Entity
    # Spawns our robot in Gazebo using the /robot_description topic published by rsp.
    spawn_entity = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=[
            '-name', 'warehouse_robot',
            '-topic', 'robot_description',
            '-x', '0.0',
            '-y', '0.0',
            '-z', '0.2'
        ],
        output='screen'
    )
    
    # 4. ROS-Gazebo Bridge (ros_gz_bridge)
    # Bridges Gazebo Transport topics (DDS-like) to ROS 2 topics.
    # Syntax: /gazebo_topic@ros2_msg_type[direction]ignition_msg_type
    # Directions: 
    #   "[" means Gazebo -> ROS 2
    #   "]" means ROS 2 -> Gazebo
    #   "@" means Bidirectional
    bridge = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=[
            # cmd_vel (ROS 2 to Gazebo) - controls movement
            '/cmd_vel@geometry_msgs/msg/Twist]ignition.msgs.Twist',
            # odom (Gazebo to ROS 2) - provides wheel odometry
            '/odom@nav_msgs/msg/Odometry[ignition.msgs.Odometry',
            # scan (Gazebo to ROS 2) - LiDAR scan points
            '/scan@sensor_msgs/msg/LaserScan[ignition.msgs.LaserScan',
            # camera/image_raw (Gazebo to ROS 2) - Camera feed
            '/camera/image_raw@sensor_msgs/msg/Image[ignition.msgs.Image',
            # imu (Gazebo to ROS 2) - Inertial Measurement Unit data
            '/imu@sensor_msgs/msg/Imu[ignition.msgs.IMU',
            # tf (Gazebo to ROS 2) - Bridges odom -> base_footprint coordinate transform
            '/model/warehouse_robot/tf@tf2_msgs/msg/TFMessage[ignition.msgs.Pose_V',
            # joint_states (Gazebo to ROS 2) - Wheel rotations
            '/joint_states@sensor_msgs/msg/JointState[ignition.msgs.Model'
        ],
        remappings=[
            # Remap Gazebo's model-specific tf topic to standard ROS /tf topic
            ('/model/warehouse_robot/tf', '/tf')
        ],
        output='screen'
    )
    
    # 5. RViz2 Visualization Node
    # Launches RViz with a pre-saved layout config file.
    rviz_config = os.path.join(pkg_path, 'rviz', 'robot_config.rviz')
    rviz = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        arguments=['-d', rviz_config],
        parameters=[{'use_sim_time': True}],
        output='screen'
    )
    
    return LaunchDescription([
        rsp,
        gazebo,
        spawn_entity,
        bridge,
        rviz
    ])
