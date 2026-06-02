#!/usr/bin/env python3
"""
Teleoperación del robot móvil — teclas personalizadas.

  i → avanzar
  d → retroceder
  j → girar izquierda
  l → girar derecha
  k → parar
  q → salir

Uso:
  ros2 run my_robot_gazebo teleop_custom
  o directamente:
  python3 teleop_custom.py
"""

import sys
import tty
import termios

import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist

# ── Velocidades (ajusta según el comportamiento deseado) ──────────────────────
SPEED_LINEAR  = 0.15   # m/s
SPEED_ANGULAR = 0.8    # rad/s

BANNER = """
══════════════════════════════════
  Teleoperación  —  Robot Móvil
══════════════════════════════════
  i  →  Avanzar
  d  →  Retroceder
  j  →  Girar izquierda
  l  →  Girar derecha
  k  →  Parar
  q  →  Salir
══════════════════════════════════
Vel. lineal : {lin:.2f} m/s
Vel. angular: {ang:.2f} rad/s
Publicando en: /cmd_vel
──────────────────────────────────
"""

# (linear_x, angular_z)
KEY_BINDINGS = {
    'i': ( SPEED_LINEAR,   0.0),
    'd': (-SPEED_LINEAR,   0.0),
    'j': ( 0.0,            SPEED_ANGULAR),
    'l': ( 0.0,           -SPEED_ANGULAR),
    'k': ( 0.0,            0.0),
}

KEY_LABELS = {
    'i': 'Avanzando',
    'd': 'Retrocediendo',
    'j': 'Girando izquierda',
    'l': 'Girando derecha',
    'k': 'Parado',
}


def get_key(tty_settings):
    """Lee una tecla en modo raw (sin esperar Enter)."""
    tty.setraw(sys.stdin.fileno())
    ch = sys.stdin.read(1)
    termios.tcsetattr(sys.stdin, termios.TCSADRAIN, tty_settings)
    return ch


def make_twist(linear_x: float, angular_z: float) -> Twist:
    msg = Twist()
    msg.linear.x  = linear_x
    msg.angular.z = angular_z
    return msg


def main():
    rclpy.init()
    node = rclpy.create_node('teleop_custom')
    pub  = node.create_publisher(Twist, '/cmd_vel', 10)

    tty_settings = termios.tcgetattr(sys.stdin)

    print(BANNER.format(lin=SPEED_LINEAR, ang=SPEED_ANGULAR))

    try:
        while rclpy.ok():
            key = get_key(tty_settings)

            if key == 'q':
                break

            if key in KEY_BINDINGS:
                lin, ang = KEY_BINDINGS[key]
                pub.publish(make_twist(lin, ang))
                print(f'\r  [{key}]  {KEY_LABELS[key]:<25}', end='', flush=True)
            else:
                print(f'\r  Tecla "{key}" no asignada. Usa i/d/j/l/k/q  ', end='', flush=True)

    except Exception as exc:
        print(f'\nError: {exc}')
    finally:
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, tty_settings)
        pub.publish(make_twist(0.0, 0.0))   # parar al salir
        node.destroy_node()
        rclpy.shutdown()
        print('\n\nTeleoperación finalizada. Robot detenido.')


if __name__ == '__main__':
    main()
