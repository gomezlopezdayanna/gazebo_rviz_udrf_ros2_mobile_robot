# my_robot_gazebo — Robot Móvil Autónomo

Paquete ROS 2 para simular el robot móvil diferencial autónomo en **Gazebo clásico (Gazebo 11)**.

---

## Sensores implementados

| # | Sensor | Modelo | Tópico ROS 2 | Tipo mensaje |
|---|--------|--------|--------------|--------------|
| 1 | IR Sharp Izq. | GP2Y0A21 | `/sharp_ir/left` | `sensor_msgs/Range` |
| 2 | IR Sharp Der. | GP2Y0A21 | `/sharp_ir/right` | `sensor_msgs/Range` |
| 3 | Ultrasónico Frontal | HC-SR04 | `/ultrasonic/front` | `sensor_msgs/Range` |
| 4 | Ultrasónico Trasero | HC-SR04 | `/ultrasonic/rear` | `sensor_msgs/Range` |
| 5 | Seguidor línea Izq. | IR digital | `/line_follower/left` | `sensor_msgs/Range` |
| 6 | Seguidor línea Der. | IR digital | `/line_follower/right` | `sensor_msgs/Range` |
| 7 | Cámara | ESP32-CAM | `/esp32_cam/image_raw` | `sensor_msgs/Image` |
| 8 | IMU | MPU-6050 | `/imu/data` | `sensor_msgs/Imu` |
| 9 | RFID | RC522 | `/rfid/range` | `sensor_msgs/Range` |
| — | Odometría | (diff drive) | `/odom` | `nav_msgs/Odometry` |
| — | Estado ruedas | N20 x2 | `/joint_states` | `sensor_msgs/JointState` |

---

## Estructura del workspace

```
ros2_ws/src/
├── my_robot_description/     ← paquete existente (meshes, URDF base, RViz)
│   ├── meshes/
│   │   ├── base_link.STL
│   │   ├── R-I_Link.STL
│   │   └── R-D_Link.STL
│   ├── urdf/udrffinnnnnalllll.urdf
│   ├── rviz/display.rviz
│   └── launch/display.launch.py
│
└── my_robot_gazebo/          ← ESTE paquete
    ├── urdf/robot_gazebo.urdf     ← URDF completo con plugins + sensores
    ├── worlds/robot_world.world   ← Mundo con línea negra + tags RFID
    ├── launch/gazebo.launch.py
    ├── config/teleop.yaml
    ├── CMakeLists.txt
    └── package.xml
```

---

## Instalación

```bash
# 1. Copiar al workspace
cp -r my_robot_gazebo ~/ros2_ws/src/

# 2. Instalar dependencias
cd ~/ros2_ws
rosdep install --from-paths src --ignore-src -r -y

# 3. Si gazebo_ros_pkgs no se instala:
sudo apt install ros-humble-gazebo-ros-pkgs ros-humble-gazebo-plugins

# 4. Compilar
colcon build --symlink-install
source install/setup.bash
```

---

## Uso

```bash
# Lanzar todo (Gazebo + RViz)
ros2 launch my_robot_gazebo gazebo.launch.py

# Sin RViz
ros2 launch my_robot_gazebo gazebo.launch.py launch_rviz:=false

# Teleoperación (otra terminal)
ros2 run teleop_twist_keyboard teleop_twist_keyboard \
  --ros-args --remap cmd_vel:=/cmd_vel
```

---

## Verificar sensores activos

```bash
# Ver todos los tópicos publicados
ros2 topic list

# Leer sensor Sharp izquierdo
ros2 topic echo /sharp_ir/left

# Leer ultrasónico frontal
ros2 topic echo /ultrasonic/front

# Ver imagen de la ESP32-CAM
ros2 run rqt_image_view rqt_image_view /esp32_cam/image_raw

# Ver datos IMU
ros2 topic echo /imu/data

# Ver seguidor de línea
ros2 topic echo /line_follower/left

# Ver detección RFID
ros2 topic echo /rfid/range
```

---

## Mundo de simulación

El archivo `robot_world.world` incluye:
- **Suelo blanco** — contraste para los seguidores de línea
- **Línea negra en bucle** — circuito rectangular para seguimiento de línea
- **2 tags RFID** (bloques amarillos) — en `/rfid_tag_1` y `/rfid_tag_2`
- **3 obstáculos** (rojo, azul, verde) — para probar Sharp y ultrasonidos
- **Paredes perimetrales** — para contener el robot

---

## Notas importantes

### Seguidor de línea
El plugin ray sensor detecta la distancia al suelo. Tu nodo de control debe comparar
la reflectividad (línea negra = sin retorno / suelo blanco = retorno corto):
```python
# Si range == max_range → superficie oscura (línea negra)
# Si range < threshold  → superficie clara (suelo blanco)
```

### RFID
Gazebo no tiene plugin nativo RFID. Se simula con un sensor de proximidad frontal
(rango 5 cm). Tu nodo de control debe suscribirse a `/rfid/range` y determinar
cuándo está sobre un tag según la distancia medida.

### ESP32-CAM
La imagen se publica en `/esp32_cam/image_raw`. Para procesamiento autónomo
(detección de objetos, líneas, etc.) usa `image_transport` o `cv_bridge`.

### IMU
Datos en `/imu/data` con ruido gaussiano calibrado para MPU-6050.
Frame: `imu_link` (centro del robot).

---

## Referencias
- URDF base: https://github.com/gomezlopezdayanna/ros2_mobile_robot
- RViz: https://github.com/gomezlopezdayanna/rviz_ros2_mobile_robot
