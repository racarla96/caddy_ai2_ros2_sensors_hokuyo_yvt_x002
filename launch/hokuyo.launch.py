"""Lanza el LiDAR 3D Hokuyo YVT-X002.

Publica <namespace>/hokuyo_yvt_x002/{points,imu,mag} (mismo patrón que el Helios).

Argumentos:
  ip         dirección del sensor (por defecto la de config/hokuyo3d.yaml)
  namespace  espacio de nombres (por defecto vacío)
  rviz       true para abrir RViz con rviz/hokuyo_yvt_x002.rviz (necesita pantalla;
             la configuración supone namespace vacío y el frame_id por defecto)
"""
import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, EmitEvent, OpaqueFunction, RegisterEventHandler
from launch.conditions import IfCondition
from launch.event_handlers import OnProcessExit
from launch.events import Shutdown
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def launch_setup(context):
    share = get_package_share_directory('caddy_ai2_ros2_sensors_hokuyo_yvt_x002')
    overrides = {}
    ip = LaunchConfiguration('ip').perform(context)
    if ip:
        overrides['ip'] = ip

    driver = Node(
        package='hokuyo3d', executable='hokuyo3d_node', name='hokuyo_yvt_x002',
        namespace=LaunchConfiguration('namespace'), output='screen',
        parameters=[os.path.join(share, 'config', 'hokuyo3d.yaml'), overrides])

    rviz = Node(
        package='rviz2', executable='rviz2', output='log',
        arguments=['-d', os.path.join(share, 'rviz', 'hokuyo_yvt_x002.rviz')],
        condition=IfCondition(LaunchConfiguration('rviz')))

    # Si el driver muere (sensor apagado o sin red), cerrar el launch para que se note.
    on_exit = RegisterEventHandler(OnProcessExit(
        target_action=driver, on_exit=[EmitEvent(event=Shutdown())]))
    return [driver, rviz, on_exit]


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument('ip', default_value=''),
        DeclareLaunchArgument('namespace', default_value=''),
        DeclareLaunchArgument('rviz', default_value='false'),
        OpaqueFunction(function=launch_setup),
    ])
