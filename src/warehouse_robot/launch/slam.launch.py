import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

def generate_launch_description():
    # Set up use_sim_time (True by default for simulation)
    use_sim_time = LaunchConfiguration('use_sim_time')
    
    # Path to SLAM toolbox configuration parameters
    pkg_path = get_package_share_directory('warehouse_robot')
    slam_params = os.path.join(pkg_path, 'config', 'mapper_params_online_async.yaml')
    
    # Launch slam_toolbox online async node
    slam_toolbox = Node(
        package='slam_toolbox',
        executable='async_slam_toolbox_node',
        name='slam_toolbox',
        output='screen',
        parameters=[
            slam_params, 
            {'use_sim_time': use_sim_time}
        ]
    )
    
    return LaunchDescription([
        DeclareLaunchArgument('use_sim_time', default_value='true',
                              description='Use simulation clock if true'),
        slam_toolbox
    ])
