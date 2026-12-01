# Proyecto final — Robot araña autónomo (variante robot móvil)

Universidad de Guadalajara · Mecatrónica Inteligente · Programación de Robots
ROS 2 Humble · Ubuntu 22.04 · Gazebo (Ignition Fortress) · `ros_gz`

La araña parte de una **base**, detecta con una cámara cenital fija 4 cubos de colores, planea con
**A\*** sobre un mapa de ocupación una ruta que rodea un muro y una caja, llega a cada cubo
(radio de llegada), **regresa a la base** y desde ahí traza una ruta nueva al siguiente. Al final
reporta métricas (consola, JSON y CSV).

**Variante de clasificación:** por color (4 clases). El color define el orden de visita
(`target_order`: rojo → verde → azul → amarillo, configurable).

## Paquetes

| Paquete | Contenido |
|---|---|
| `spider_description` | URDF/Xacro de la araña, mundo SDF (mesa 8.5×6.4 m, obstáculos y cubos con colisión, **cámara cenital**), `bridge.yaml`, configuración de RViz |
| `spider_autonomy` | `vision.py` (CV clásico + IA), `perception_node`, `planner.py` (A\*), `fsm_planner_node`, `scenario.py`, `evaluate_perception`, launch único y pruebas |

> El PDF sugiere cinco paquetes (description, moveit_config, vision, task, bringup). Aquí son dos:
> en la variante de robot móvil no hay MoveIt, y visión + tarea + bringup viven en
> `spider_autonomy` como módulos separados (`vision.py` no depende de ROS, por eso se puede
> probar y evaluar sin Gazebo).

## Instalación

```bash
sudo apt update
sudo apt install ros-humble-ros-gz python3-sklearn python3-opencv python3-numpy \
                 ros-humble-cv-bridge ros-humble-rviz2 ros-humble-xacro \
                 ros-humble-robot-state-publisher ros-humble-rosbag2
# NumPy 2 rompe cv_bridge en Humble; si ves "_ARRAY_API not found":  pip3 install "numpy<2"

mkdir -p ~/ros2_ws/src && cp -r spider_description spider_autonomy ~/ros2_ws/src/
cd ~/ros2_ws
rosdep install --from-paths src --ignore-src -y     # alternativa a la línea apt de arriba
rm -rf build install log                            # si antes compilaste desde otra ruta
colcon build --symlink-install
source install/setup.bash
```

## Ejecución (un solo launch)

```bash
ros2 launch spider_autonomy spider_full_system.launch.py
```

Levanta Gazebo con el mundo, el robot, `ros_gz_bridge`, el TF estático de la cámara,
percepción, FSM y RViz 2. **Cerrar siempre con `Ctrl+C`** (con `Ctrl+Z` los procesos quedan
suspendidos; si pasa: `pkill -9 -f "ign gazebo"; pkill -9 -f ruby; pkill -9 -f parameter_bridge; ros2 daemon stop`).

Argumentos opcionales:

| Argumento | Efecto |
|---|---|
| `record_bag:=true bag_name:=corrida_1` | graba un rosbag de la corrida en `~/spider_results/corrida_1` |
| `results_dir:=/ruta` | carpeta de reportes (por defecto `~/spider_results`) |
| `arrival_radius:=0.85` | radio de llegada al cubo (m) |
| `capture_dataset:=true` | guarda muestras reales de Gazebo (`gazebo_samples.npz`) para validar / reentrenar la IA |

## Entregables de la corrida

Todo se escribe en `~/spider_results/`:

| Archivo | Contenido |
|---|---|
| `run_report.json`, `object_metrics.csv` | tasa de llegada, tiempo, longitud de ruta, distancia final por objeto, replanificaciones, contactos |
| `runs_summary.csv` | una fila por corrida (repite varias veces para la tasa de éxito del reporte) |
| `perception_metrics.json` | exactitud clásico vs IA, tiempos, error de pose, falsos positivos, casos de falla (en vivo, contra la verdad del SDF) |
| `perception_eval.json` | comparación offline bajo distintas luces (ver abajo) |
| `<bag_name>/` | rosbag (con `record_bag:=true`) |

```bash
ros2 run spider_autonomy evaluate_perception --frames 40        # sin Gazebo
ros2 run spider_autonomy evaluate_perception --gazebo-samples ~/spider_results/gazebo_samples.npz
rqt_graph                                                         # captura del grafo de nodos
ros2 bag record -a -o corrida_completa                            # alternativa manual al launch arg
pytest spider_autonomy/test                                       # o:  colcon test --packages-select spider_autonomy
```

## Arquitectura

```
Gazebo (mundo + cámara cenital) ──ros_gz_bridge──> /overhead_camera/{image_raw,camera_info}
                                                        │
                       TF: odom → overhead_camera_optical_frame (calibración extrínseca)
                                                        ▼
                                           perception_node (CV clásico + IA MLP)
                          marcadores /detected_objects_markers · TF object_<color> · /perception/debug_image
                                                        ▼
  /odom ──────────────────────────────────────> fsm_planner_node (FSM + A*)
                                                  │  /cmd_vel (VelocityControl) · patas · /planned_path · /occupancy_grid
                                                  ▼                                  /fsm_state_marker
                                              Gazebo                                       ▼ RViz 2
```

Árbol TF: `odom → base_footprint → base_link → {patas, cabeza, abdomen…}` (odometría de Gazebo +
`robot_state_publisher`), `odom → overhead_camera_optical_frame` (estático) y `odom → object_<color>`
(percepción). La pose de cada objeto en el marco del robot se obtiene con
`lookup_transform('base_footprint', 'object_<color>')` (se muestra en el log de percepción).

## Máquina de estados

```mermaid
stateDiagram-v2
    [*] --> INICIO
    INICIO --> DETECTAR: sensores OK (odometría + detección)
    INICIO --> FIN: sensores KO tras 30 s (reporta causa)
    DETECTAR --> PLANIFICAR_Y_NAVEGAR: objeto localizado + ruta A* nueva
    DETECTAR --> RECUPERACIÓN: sin detección (10 s) / sin ruta
    DETECTAR --> FIN: no quedan objetos
    PLANIFICAR_Y_NAVEGAR --> LLEGADA: distancia <= radio de llegada
    PLANIFICAR_Y_NAVEGAR --> RECUPERACIÓN: atasco (6 s) / tiempo (90 s)
    LLEGADA --> RETROCEDER: verificada y registrada
    LLEGADA --> RECUPERACIÓN: no verificada
    RETROCEDER --> REGRESAR_BASE: cola despejada del cubo
    REGRESAR_BASE --> DETECTAR: en la base, quedan objetos
    REGRESAR_BASE --> FIN: en la base, sin objetos
    REGRESAR_BASE --> RECUPERACIÓN: atasco / tiempo
    RECUPERACIÓN --> DETECTAR: reintento (máx. 3)
    RECUPERACIÓN --> REGRESAR_BASE: reintento del regreso
    RECUPERACIÓN --> DETECTAR: descarta el objeto tras 3 fallos
    FIN --> [*]
```

Equivalencia con la tabla del PDF (§2.5): HOME→`INICIO`, DETECTAR→`DETECTAR`,
APROXIMAR→`PLANIFICAR_Y_NAVEGAR`, VERIFICAR→`LLEGADA`, RECUPERACIÓN→`RECUPERACIÓN`, FIN→`FIN`.
`RETROCEDER` y `REGRESAR_BASE` son estados adicionales (el cubo tiene colisión y la cola de la
araña cuelga ~0.8 m detrás del centro, así que se separa antes de girar).

## Requisitos del proyecto → dónde se cumplen

| Req. | Cómo |
|---|---|
| RF1 Simulación / control | Gazebo; movimiento por el plugin `VelocityControl` (`/cmd_vel`) y patas con `JointPositionController` (ver justificación) |
| RF2 Sensor virtual | cámara en `spider_world.sdf` (plugin `Sensors`), 320×240 @ 8 Hz, `image_raw` + `camera_info` por `ros_gz_bridge` |
| RF3 Percepción + TF2 | `perception_node`: pixel → rayo → plano de la cara superior del cubo con la transformación leída de **TF2** y los intrínsecos de `camera_info`; publica marcadores y frames `object_<color>` |
| RF4 Planificación | A\* sobre mapa de ocupación inflado (`/occupancy_grid`), ruta en `/planned_path`; ejecución por `/cmd_vel` |
| RF5 FSM | `fsm_planner_node.py` (diagrama arriba) con recuperación acotada |
| RF6 IA | MLP (IA-2) entrenado con datos sintéticos vs HSV clásico; exactitud, tiempos, fallas y discusión (abajo) |
| RF7 RViz / diagnóstico | modelo, TF, objetos, texto de estado de la FSM, ruta, mapa de ocupación, imagen de depuración; rosbag y `rqt_graph` |
| RF8 Reproducibilidad | un launch, este README, `package.xml` con todas las dependencias, pruebas |

### Justificaciones técnicas (para el reporte)

* **A\* propio en lugar de Nav2.** El entorno es pequeño y conocido por la cámara fija; A\* sobre
  una rejilla de 0.1 m con inflación de 0.95 m (radio de giro real de la araña: la panza cuelga
  ~0.8 m) es transparente, se puede medir y probar sin Gazebo, y evita configurar costmaps, AMCL y
  behavior trees para un robot sin LiDAR.
* **`VelocityControl` de Gazebo en lugar de `diff_drive_controller`.** El PDF permite "el plugin de
  movimiento de Gazebo". El robot no tiene ruedas (las patas son visuales con animación), así que un
  `diff_drive_controller` no tendría articulaciones de tracción que controlar.
* **Cámara fija eye-to-hand.** Ve toda la mesa (no hay que girar para buscar) y su pose en el árbol
  TF es una calibración extrínseca conocida. La pose del objeto se expresa en el marco fijo `odom`,
  como pide la variante móvil.
* **Radio de llegada 0.85 m** (PDF sugiere 0.3 m "ajustable al tamaño del robot"): la cabeza llega a
  0.55 m del centro, el cubo mide 0.25 m y tiene colisión, así que < 0.7 m es físicamente imposible.
* **IA-2.** MLP (16, 8) sobre el color RGB medio del objeto. Datos sintéticos que varían iluminación
  (×0.4–1.3), tinte, textura/material, mezcla con el fondo en los bordes y ruido; opcionalmente se
  suman muestras reales de Gazebo (`capture_dataset:=true`). Si la IA duda (< 0.55) cede al método
  clásico. Los dos métodos se evalúan **por separado** contra la verdad del SDF.

### Comparación clásico vs IA

`evaluate_perception` renderiza escenas cenitales con la geometría real de la cámara (luz 0.35–1.3,
tinte cálido/frío, ruido) y reporta exactitud, tasa de detección, falsos positivos, error de pose,
tiempo por inferencia (media / desv. / p95), matriz de confusión y casos de falla.
El nodo hace lo mismo en vivo (`perception_metrics.json`). Hallazgos documentados al desarrollar el
detector: el borde suavizado de un cubo producía una detección "fantasma" de otro color (se corrige
con apertura morfológica y área por píxeles); el rojo cruza 0/180 de matiz y hay que unir sus dos
máscaras; bajo luz cálida y tenue el amarillo se desplaza a un matiz de ~20 y cae fuera de los
umbrales (limitación común a ambos métodos, porque comparten la segmentación).

## Coherencia del escenario (importante si se modifica)

`scenario.py` es la fuente única para FSM, percepción y launch; **debe coincidir con
`worlds/spider_world.sdf`** y `pytest spider_autonomy/test/test_scenario.py` lo verifica
(obstáculos, cubos, cámara, mesa y topics del bridge). Si mueves una caja o un cubo, cámbialo en el
SDF y en `scenario.py`. Los cubos se detectan con la cámara, así que cambiar *sus* posiciones no
requiere tocar el código de la FSM; `GROUND_TRUTH` solo se usa para evaluar.

## Problemas frecuentes

| Síntoma | Causa / solución |
|---|---|
| `No module named 'sklearn'` y la araña no se mueve | `sudo apt install python3-sklearn` |
| `INICIO: esperando sensores ['detecciones']` | la percepción no corre o no llega la imagen: `ros2 topic hz /overhead_camera/image_raw`, `ros2 node list` |
| `Sin ruta libre hacia [x]` | el cubo quedó dentro de la zona inflada de un obstáculo: reubícalo |
| `The source directory ... does not exist` al compilar | caché vieja: `rm -rf build install log` |
