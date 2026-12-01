import rclpy
from rclpy.node import Node
from tf2_ros import Buffer, TransformListener
from rclpy.time import Time


class TFWatcher(Node):
    def __init__(self):
        super().__init__('tf_watcher')

        self.buf = Buffer()
        self.tl = TransformListener(self.buf, self)

        self.timer = self.create_timer(1.0, self.tick)

    def tick(self):
        try:
            # 查询 my_sensor 相对于 odom 的最新位姿
            t = self.buf.lookup_transform(
                'odom',
                'my_sensor',
                Time()
            )

            tr = t.transform.translation
            rot = t.transform.rotation

            self.get_logger().info(
                f'my_sensor in odom: '
                f'x={tr.x:.3f}, y={tr.y:.3f}, z={tr.z:.3f}'
            )

        except Exception as e:
            self.get_logger().warn(
                f'查询失败，请检查 TF 树：{e}'
            )


def main():
    rclpy.init()
    node = TFWatcher()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
