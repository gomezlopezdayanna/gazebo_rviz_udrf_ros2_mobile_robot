#!/usr/bin/env python3
"""
Nodo seguidor de línea negra — sensores TCRT5000 simulados.

Suscribe:
  /line_follower/left   (sensor_msgs/Range)  — sensor izquierdo
  /line_follower/right  (sensor_msgs/Range)  — sensor derecho

Publica:
  /cmd_vel  (geometry_msgs/Twist)

Principio de detección
──────────────────────
Los sensores son rays apuntando hacia abajo (z=0.006 m sobre el suelo).
  • Suelo blanco (z=0):     rayo viaja ~0.006 m → Range.range ≈ 0.006
  • Línea negra (z=0.001):  rayo viaja ~0.005 m → Range.range ≈ 0.005

Un rango < BLACK_THRESHOLD indica que el sensor está sobre la línea negra.

Algoritmo (configuración de estribo / straddling)
────────────────────────────────────────────────────
  Izq=NEGRO, Der=NEGRO → avanza recto (en sección ancha o cruce)
  Izq=NEGRO, Der=BLANCO → solo izquierdo detecta → girar DERECHA para centrar
  Izq=BLANCO, Der=NEGRO → solo derecho detecta  → girar IZQUIERDA para centrar
  Izq=BLANCO, Der=BLANCO → ninguno detecta → robot centrado entre sensores o perdido
                           → continúa recto (línea pasa entre los dos sensores)

Uso:
  ros2 run my_robot_gazebo line_follower_node
  (debe haber un Gazebo corriendo con el URDF que publica los sensores)

Parar el nodo para retomar teleoperación:  Ctrl+C
"""

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Range
from geometry_msgs.msg import Twist


# ── Parámetros de detección ───────────────────────────────────────────────────
# Suelo blanco: ~0.006 m  |  Línea negra: ~0.005 m  →  umbral 0.0053 m
BLACK_THRESHOLD = 0.0053   # m — si range < threshold → sobre línea negra

# ── Velocidades del seguidor ──────────────────────────────────────────────────
FOLLOW_SPEED    = 0.08    # m/s  — velocidad avance
TURN_SPEED      = 0.5     # rad/s — velocidad giro de corrección
SEARCH_TURN     = 0.3     # rad/s — giro de búsqueda cuando pierde la línea


class LineFollowerNode(Node):

    def __init__(self):
        super().__init__('line_follower_node')

        self._left_range  = None
        self._right_range = None

        self._pub = self.create_publisher(Twist, '/cmd_vel', 10)

        self.create_subscription(Range, '/line_follower/left',
                                 self._cb_left,  10)
        self.create_subscription(Range, '/line_follower/right',
                                 self._cb_right, 10)

        # Timer de control a 20 Hz
        self.create_timer(0.05, self._control_loop)

        self.get_logger().info(
            f'LineFollower activo | umbral={BLACK_THRESHOLD:.4f} m | '
            f'speed={FOLLOW_SPEED} m/s | turn={TURN_SPEED} rad/s'
        )

    # ── Callbacks de sensores ─────────────────────────────────────────────────

    def _cb_left(self, msg: Range):
        self._left_range = msg.range

    def _cb_right(self, msg: Range):
        self._right_range = msg.range

    # ── Loop de control ───────────────────────────────────────────────────────

    def _control_loop(self):
        if self._left_range is None or self._right_range is None:
            return  # esperar primer mensaje de ambos sensores

        left_black  = self._left_range  < BLACK_THRESHOLD
        right_black = self._right_range < BLACK_THRESHOLD

        twist = Twist()

        if left_black and right_black:
            # Ambos en línea: avanza recto
            twist.linear.x  = FOLLOW_SPEED
            twist.angular.z = 0.0
            state = 'AMBOS en línea → RECTO'

        elif left_black and not right_black:
            # Solo izquierdo detecta → el robot se desvió hacia la derecha
            # Corregir: girar a la derecha (angular.z negativo)
            twist.linear.x  = FOLLOW_SPEED * 0.5
            twist.angular.z = -TURN_SPEED
            state = 'IZQ en línea → GIRAR DERECHA'

        elif not left_black and right_black:
            # Solo derecho detecta → el robot se desvió hacia la izquierda
            # Corregir: girar a la izquierda (angular.z positivo)
            twist.linear.x  = FOLLOW_SPEED * 0.5
            twist.angular.z = TURN_SPEED
            state = 'DER en línea → GIRAR IZQUIERDA'

        else:
            # Ninguno detecta → línea pasa entre los dos sensores (centrado)
            # o el robot perdió la línea → avanza recto con búsqueda suave
            twist.linear.x  = FOLLOW_SPEED
            twist.angular.z = 0.0
            state = 'NINGUNO → RECTO (centrado o búsqueda)'

        self._pub.publish(twist)

        # Log periódico (cada ~1 s) sin saturar consola
        self.get_logger().info(
            f'L={self._left_range:.4f} R={self._right_range:.4f} | {state}',
            throttle_duration_sec=1.0
        )


def main(args=None):
    rclpy.init(args=args)
    node = LineFollowerNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        # Detener el robot al salir
        stop = Twist()
        node._pub.publish(stop)
        node.destroy_node()
        rclpy.shutdown()
        print('\nSeguidor de línea detenido. Robot parado.')


if __name__ == '__main__':
    main()
