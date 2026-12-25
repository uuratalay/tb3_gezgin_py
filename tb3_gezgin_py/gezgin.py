import math

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult


class Gezgin(Node):
    """Haritadaki 5 noktaya sirayla gezinen dugum.

    Noktalar koda gomulu DEGIL; parametre dosyasindan (config/noktalar.yaml)
    okunur. Boylece nokta degistirmek icin kodu degil, yaml'i duzenlersin.
    """

    def __init__(self):
        super().__init__('gezgin')
        # Parametreler yaml'dan yuklenir. Varsayilan degerler sadece
        # dosya verilmezse devreye girer.
        self.declare_parameter('baslangic', [0.0, 0.0, 0.0])  # x, y, yaw
        self.declare_parameter('x', [1.0])
        self.declare_parameter('y', [0.0])
        self.declare_parameter('yaw', [0.0])

    def pose_olustur(self, nav, x, y, yaw):
        """x, y (metre) ve yaw (radyan) -> map cercevesinde PoseStamped."""
        p = PoseStamped()
        p.header.frame_id = 'map'
        p.header.stamp = nav.get_clock().now().to_msg()
        p.pose.position.x = float(x)
        p.pose.position.y = float(y)
        # 2B'de donus sadece z-w kuaterniyonu ile ifade edilir
        p.pose.orientation.z = math.sin(float(yaw) / 2.0)
        p.pose.orientation.w = math.cos(float(yaw) / 2.0)
        return p


def main(args=None):
    rclpy.init(args=args)
    node = Gezgin()
    nav = BasicNavigator()

    # --- Parametreleri oku ---
    xs = list(node.get_parameter('x').value)
    ys = list(node.get_parameter('y').value)
    yaws = list(node.get_parameter('yaw').value)
    bas = list(node.get_parameter('baslangic').value)

    if not (len(xs) == len(ys) == len(yaws)):
        node.get_logger().error(
            'x, y, yaw listelerinin uzunlugu ayni olmali! '
            f'(x={len(xs)}, y={len(ys)}, yaw={len(yaws)})')
        node.destroy_node()
        rclpy.shutdown()
        return

    # --- 1) Baslangic konumunu bildir ---
    # turtlebot3_world'de robot (0,0,0) noktasinda dogar.
    node.get_logger().info(
        f'Baslangic konumu ayarlaniyor: ({bas[0]:.2f}, {bas[1]:.2f})')
    nav.setInitialPose(node.pose_olustur(nav, bas[0], bas[1], bas[2]))

    # --- 2) Nav2 tamamen ayaga kalkana kadar bekle ---
    node.get_logger().info('Nav2 aktif olmasi bekleniyor...')
    nav.waitUntilNav2Active()
    node.get_logger().info('Nav2 aktif. Gezinme basliyor.')

    # --- 3) Her noktaya sirayla git, sonucu ekrana yaz (bonus) ---
    toplam = len(xs)
    basarili = 0
    for i in range(toplam):
        hedef = node.pose_olustur(nav, xs[i], ys[i], yaws[i])
        node.get_logger().info(
            f'[{i + 1}/{toplam}] Hedefe gidiliyor: '
            f'x={xs[i]:.2f}  y={ys[i]:.2f}  yaw={yaws[i]:.2f}')
        nav.goToPose(hedef)

        # Gorev bitene kadar bekle; arada kalan mesafeyi ara sira yaz
        sayac = 0
        while not nav.isTaskComplete():
            sayac += 1
            geri = nav.getFeedback()
            if geri is not None and sayac % 20 == 0:
                node.get_logger().info(
                    f'      ... kalan mesafe: {geri.distance_remaining:.2f} m')

        sonuc = nav.getResult()
        if sonuc == TaskResult.SUCCEEDED:
            basarili += 1
            node.get_logger().info(f'[{i + 1}/{toplam}] SONUC: VARILDI ✓')
        elif sonuc == TaskResult.CANCELED:
            node.get_logger().warn(f'[{i + 1}/{toplam}] SONUC: IPTAL EDILDI ✗')
        else:
            node.get_logger().error(f'[{i + 1}/{toplam}] SONUC: BASARISIZ ✗')

    node.get_logger().info(
        f'Gezinme tamamlandi. {basarili}/{toplam} noktaya ulasildi.')

    nav.lifecycleShutdown()
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()
