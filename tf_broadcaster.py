import math

import rclpy
from rclpy.node import Node
from tf2_ros import StaticTransformBroadcaster
from geometry_msgs.msg import TransformStamped


class VirtualSensorTF(Node):
    def __init__(self):
        super().__init__('virtual_sensor_tf')

        self.br = StaticTransformBroadcaster(self)

        t = TransformStamped()
        t.header.stamp = self.get_clock().now().to_msg()
        t.header.frame_id = 'base_footprint'
        t.child_frame_id = 'my_sensor'

        # 虚拟传感器的位置，单位：米
        t.transform.translation.x = 0.2
        t.transform.translation.y = 0.0
        t.transform.translation.z = 0.15

        # 绕 Y 轴旋转 15 度，换算成四元数
        pitch = math.radians(15.0)
        t.transform.rotation.x = 0.0
        t.transform.rotation.y = math.sin(pitch / 2.0)
        t.transform.rotation.z = 0.0
        t.transform.rotation.w = math.cos(pitch / 2.0)

        self.br.sendTransform(t)
        self.get_logger().info('已广播 my_sensor 坐标系')


def main():
    rclpy.init()
    node = VirtualSensorTF()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
