import os
from launch import LaunchDescription
from launch.actions import ExecuteProcess, TimerAction
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
import xacro

def generate_launch_description():
    pkg_name = 'rr_arm'

    urdf_xacro_file = os.path.join(get_package_share_directory(pkg_name), 'urdf', 'rr_arm_bot.urdf.xacro')
    urdf_output_file = os.path.join('/tmp', 'rr_arm_bot.urdf')
    world_file = os.path.join(get_package_share_directory(pkg_name), 'worlds', 'base.sdf')

    robot_description_raw = xacro.process_file(urdf_xacro_file).toxml()

    with open(urdf_output_file, 'w') as f:
        f.write(robot_description_raw)

    gazebo_cmd = ExecuteProcess(
        cmd=['ign', 'gazebo', world_file, '--verbose'],
        output='screen',
    )

    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{'robot_description': robot_description_raw}],
        output='screen',
    )

    spawn_cmd = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=[
            '-name', 'rr_arm_bot',
            '-file', urdf_output_file
        ],
        output='screen',
    )

    ros2_control_node = Node(
        package='controller_manager',
        executable='ros2_control_node',
        parameters=[
            {'robot_description': robot_description_raw},
            os.path.join(get_package_share_directory('rr_arm'), 'config', 'control.yaml'),
        ],
        output='screen',
    )

    joint_state_broadcaster_spawner = Node(
        package="controller_manager",
        executable="spawner",
        arguments=["joint_state_broadcaster", "--controller-manager", "/controller_manager"],
        output="screen",
    )

    rrbot_controller_spawner = Node(
        package="controller_manager",
        executable="spawner",
        arguments=["rrbot_controller", "--controller-manager", "/controller_manager"],
        output="screen",
    )

    rviz_config = os.path.join(
        get_package_share_directory('rr_arm'),
        'config',
        'view.rviz'
    )

    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        arguments=['-d', rviz_config],
        output='screen',
    )

    return LaunchDescription([
        gazebo_cmd,
        robot_state_publisher_node,
        spawn_cmd,
        joint_state_broadcaster_spawner,
        rviz_node,
        ros2_control_node
    ])
