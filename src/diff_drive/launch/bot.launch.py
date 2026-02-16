from launch import LaunchDescription
from launch.actions import TimerAction, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory
from launch.substitutions import Command
import os

def generate_launch_description():
    pkg_dir = get_package_share_directory('diff_drive')
    xacro_file = os.path.join(pkg_dir, 'urdf', 'diff_bot.urdf.xacro')
    rviz_config_file = os.path.join(pkg_dir, 'config', 'view.rviz')
    nav2_params = os.path.join(pkg_dir, 'config', 'nav2_params.yaml')
    world_file = os.path.join(pkg_dir, 'world', 'maze.world')

    use_sim_time = {'use_sim_time': True}

    # Robot description
    robot_state_pub = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
        parameters=[use_sim_time, {'robot_description': Command(['xacro ', xacro_file])}],
    )

    # Gazebo
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory('gazebo_ros'),
                'launch',
                'gazebo.launch.py'
            )
        ),
        launch_arguments={'world': world_file}.items(),
    )

    # Spawn robot (delayed to wait for Gazebo)
    spawn_entity = TimerAction(
        period=3.0,
        actions=[
            Node(
                package='gazebo_ros',
                executable='spawn_entity.py',
                arguments=['-topic', 'robot_description', '-entity', 'diff_bot'],
                parameters=[use_sim_time],
                output='screen'
            )
        ]
    )

    # Controller spawners
    joint_state_broadcaster = TimerAction(
        period=4.0,  # after robot spawn
        actions=[
            Node(
                package="controller_manager",
                executable="spawner",
                parameters=[use_sim_time],
                arguments=["joint_state_broadcaster"],
            )
        ]
    )

    diff_drive_controller = TimerAction(
        period=5.0,  # after joint_state_broadcaster
        actions=[
            Node(
                package="controller_manager",
                executable="spawner",
                parameters=[use_sim_time],
                arguments=["diff_drive_controller"],
            )
        ]
    )

    # Nav2 core nodes
    map_server = Node(
        package='nav2_map_server',
        executable='map_server',
        name='map_server',
        output='screen',
        parameters=[use_sim_time, nav2_params]
    )

    amcl = Node(
        package='nav2_amcl',
        executable='amcl',
        name='amcl',
        output='screen',
        parameters=[use_sim_time, nav2_params]
    )

    controller_server = Node(
        package='nav2_controller',
        executable='controller_server',
        parameters=[use_sim_time, nav2_params]
    )

    planner_server = Node(
        package='nav2_planner',
        executable='planner_server',
        parameters=[use_sim_time, nav2_params]
    )

    behavior_server = Node(
        package='nav2_behaviors',
        executable='behavior_server',
        name='behavior_server',
        output='screen',
        parameters=[use_sim_time, nav2_params],
    )

    bt_navigator = Node(
        package='nav2_bt_navigator',
        executable='bt_navigator',
        parameters=[use_sim_time, nav2_params]
    )

    lifecycle_manager = Node(
        package='nav2_lifecycle_manager',
        executable='lifecycle_manager',
        output='screen',
        parameters=[{
            'use_sim_time': True,
            'autostart': True,
            'node_names': [
                'map_server',
                'amcl',
                'controller_server',
                'planner_server',
                'behavior_server',
                'bt_navigator'
            ]
        }]
    )

    # RViz (delayed to wait for TF)
    rviz_node = TimerAction(
        period=6.0,
        actions=[
            Node(
                package="rviz2",
                executable="rviz2",
                name="rviz2",
                output="screen",
                parameters=[use_sim_time],
                arguments=["-d", rviz_config_file],
            )
        ]
    )

    return LaunchDescription([
        gazebo,
        robot_state_pub,
        spawn_entity,
        joint_state_broadcaster,
        diff_drive_controller,
        map_server,
        amcl,
        controller_server,
        planner_server,
        behavior_server,
        bt_navigator,
        lifecycle_manager,
        rviz_node
    ])
