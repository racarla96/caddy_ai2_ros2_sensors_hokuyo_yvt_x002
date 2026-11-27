# caddy_ai2_ros2_sensors_hokuyo_yvt_x002

LiDAR **3D** Hokuyo **YVT-X002** del Caddy AI2 (CERVAREC). Contiene la configuración, el lanzador, el fragmento URDF y el driver:
[`racarla96/hokuyo3d`](https://github.com/racarla96/hokuyo3d) (rama `ros2-jazzy`), un port a ROS 2 de
[`at-wat/hokuyo3d`](https://github.com/at-wat/hokuyo3d) (licencia BSD) como submódulo en `third_party/`.
La capa del protocolo (VSSP 1.1) no se ha modificado.

**ROS 2:** Jazzy | **Equipo:** ZED Box (Jetson Orin NX) | Licencia CC BY 4.0 (el driver, BSD)

## Estado (27-nov-2026, sensor S/N H1412135, firmware 307)

Las medidas de la tabla son del **driver lanzado solo** (`ros2 run hokuyo3d hokuyo3d_node`). El paquete completo **compila** en la ZED Box,
pero `hokuyo.launch.py` **aún no se ha visto publicar**: al probarlo el sensor devolvió `System fault (8)` (también sin el driver).

| Qué | Resultado |
|---|---|
| `hokuyo_yvt_x002/points` | ✅ 20 Hz, unos 43 000-47 000 puntos/s; azimut −111°..110°, elevación −5°..35° |
| `hokuyo_yvt_x002/imu`, `.../mag` | ✅ publican (1000 Hz y 100 Hz); **IMU sin calibrar** |
| Consumo del driver | ~5-6 % de un núcleo |
| Parada | limpia con Ctrl-C (SIGINT); SIGTERM sin probar |
| Distancias contra una medida real, RViz | ⏳ sin comprobar |
| Cambio de IP | ⏳ sin método documentado |

## Compilar

```bash
git clone --recurse-submodules git@github.com:racarla96/caddy_ai2_ros2_sensors_hokuyo_yvt_x002.git
colcon build --packages-select caddy_ai2_ros2_sensors_hokuyo_yvt_x002
```

Necesita Boost (`libboost-dev`, `-system`, `-chrono`, `-serialization`).

## Red

El sensor viene en `192.168.0.10` (TCP 10940), por Ethernet 100BASE-TX. El equipo necesita una dirección en esa subred.
En la ZED Box se añadió como segunda dirección de la conexión del Ethernet, sin quitar la del Helios (persiste al apagar el sensor y al reiniciar):

```bash
sudo nmcli con mod "Wired connection 1" +ipv4.addresses 192.168.0.100/24 && sudo nmcli con up "Wired connection 1"
```

(para quitarla, lo mismo con `-ipv4.addresses`). Una dirección puesta con `ip addr add` se pierde cuando cae el enlace.
Helios y Hokuyo a la vez, a través de un switch, **no se ha probado**.

## Lanzar

```bash
ros2 launch caddy_ai2_ros2_sensors_hokuyo_yvt_x002 hokuyo.launch.py          # rviz:=true si hay pantalla; ip:=... namespace:=...
```

Parámetros en `config/hokuyo3d.yaml`.

## Problemas conocidos

- **`System fault (8)`:** apareció el 27-nov tras haber funcionado; sin datos, aunque responde a ping, `VER` y `PNG`. Significado desconocido.
- **`System fault (32)` / `System boot failed (32)`:** el 27-nov el sensor respondía por red pero no entregaba datos. Más tarde se observó que
  giraba y, desde entonces, los datos llegan y no han vuelto a salir. No sabemos qué significa el código ni la causa. Revisar alimentación y que el motor gire.
- **Arranque:** la especificación del modelo hermano YVT-35LX indica ~60 s sin datos tras encender y 2-3 min hasta un barrido vertical estable,
  10-30 V y 1,5 A de arranque a 12 V. No es la del X002.
- **IMU:** las escalas son las del prototipo, fijadas en el código del driver, no leídas del sensor. En reposo el módulo de la aceleración midió 9,35 y
  8,61 m/s² en dos orientaciones. **No usarla en un filtro sin calibrar.** Sus frames (`<frame_id>_imu`, `_mag`) no están en el URDF.

## Cambio de IP (pendiente)

No hay página web (solo está abierto el TCP 10940 entre los probados: 21, 23, 80, 443, 10940) y ni el driver ni las páginas leídas de la
[wiki de VSSP](https://sourceforge.net/p/urgnetwork/wiki/vssp_en/) tienen comandos de red. Según la wiki, los nombres de parámetro tienen 4 caracteres y el
reinicio es `RST`; un comando `SET:ip=...` / `RBT` que circula en respuestas de IA no concuerda con eso y **no se ha enviado**.
Vías: herramienta *IP_Discovery* y especificación del protocolo (zona de miembros de Hokuyo) o su soporte.
