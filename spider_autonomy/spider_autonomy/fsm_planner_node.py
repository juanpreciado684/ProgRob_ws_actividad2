"""Gestor de tarea: FSM + planificador A* sobre mapa de ocupacion (variante robot movil).

Estados (Seccion 2.5 del proyecto) y transiciones:

    INICIO ──sensores OK──> DETECTAR ──objeto localizado + ruta A*──> PLANIFICAR_Y_NAVEGAR
       │                       │ ▲                                         │
       │ sensores KO (30 s)    │ │ quedan objetos                          │ dist <= radio de llegada
       ▼                       │ │                                         ▼
      FIN <──no quedan──── REGRESAR_BASE <── RETROCEDER <──verificado── LLEGADA
       ▲                                                                   │ no verificado
       │ objeto descartado / sin mas objetos                               ▼
       └──────────────────────── RECUPERACIÓN <── (sin deteccion, sin ruta, atasco, timeout)

* INICIO: pose inicial y verificacion de sensores (odometria, deteccion, camera_info, TF).
* DETECTAR: toma el siguiente objeto segun ``target_order`` (la variante de clasificacion: por
  color) y traza una ruta A* NUEVA desde la base; los demas cubos cuentan como obstaculos.
* PLANIFICAR_Y_NAVEGAR: sigue la ruta; vigila atasco (6 s sin avanzar) y tiempo maximo (90 s).
* LLEGADA: verifica que la distancia al objeto es menor al radio de llegada y registra el
  resultado (distancia a la deteccion y al cubo real del SDF, tiempo, longitud).
* RETROCEDER: separa la cola del cubo para poder girar sin rozarlo.
* REGRESAR_BASE: ruta A* de regreso a la base; ahi se vuelve a DETECTAR.
* RECUPERACIÓN: detenida 1.5 s y replanifica; tras ``max_retries`` descarta el objeto.
* FIN: reporta metricas (consola, JSON y CSV) y detiene el robot.
"""
import csv
import json
import math
import os
import time

import numpy as np
import rclpy
import tf2_ros
from geometry_msgs.msg import PoseStamped, Twist
from nav_msgs.msg import OccupancyGrid, Odometry, Path
from rclpy.node import Node
from rclpy.qos import DurabilityPolicy, QoSProfile
from rclpy.time import Time
from sensor_msgs.msg import CameraInfo
from std_msgs.msg import Float64
from visualization_msgs.msg import Marker, MarkerArray

from spider_autonomy import scenario as sc
from spider_autonomy.planner import GridPlanner, footprint_clearance, path_length


class SpiderFSMPlannerNode(Node):
    def __init__(self):
        super().__init__('spider_fsm_planner_node')

        # ---- Parametros (se pueden cambiar desde el launch / linea de comandos) ----
        self.declare_parameter('target_order', list(sc.CLASSES))
        self.declare_parameter('arrival_radius', 0.85)
        self.declare_parameter('results_dir', os.path.expanduser('~/spider_results'))
        self.target_order = [str(c) for c in self.get_parameter('target_order').value]
        # Los cubos tienen colision y la cabeza llega a 0.55 m del centro: el radio de llegada
        # debe ser > 0.55 + 0.125 (medio cubo). Con 0.85 quedan ~0.17 m libres frente al cubo.
        self.arrival_radius = float(self.get_parameter('arrival_radius').value)
        self.results_dir = str(self.get_parameter('results_dir').value)

        # ---- Estado de la FSM ----
        self.state = 'INICIO'
        self.current_target_idx = 0
        self.detected_objects = {}     # {clase: (x, y)} en odom, desde la percepcion
        self.fail_cause = 'completado'

        # ---- Escenario (fuente unica: scenario.py, igual que el SDF) ----
        self.obstacles = list(sc.OBSTACLES)
        self.base = sc.BASE
        self.cube_size = sc.CUBE_SIZE
        self.cube_inflation = 0.7      # los cubos tienen colision: se rodean al navegar
        self.map_bounds = sc.MAP_BOUNDS
        self.inflation = 0.95          # la panza/espinerete cuelgan ~0.8 m detras del centro
        self.path = []
        self.wp_idx = 0
        self.progress_ref = None       # (t, x, y) para detectar atasco
        self.returning = False         # True mientras regresa a la base entre colores
        self.base_radius = 0.3
        self.clear_dist = 1.15         # distancia al cubo visitado para poder girar sin rozarlo

        # ---- Pose del robot ----
        self.x = self.y = self.yaw = 0.0
        self.odom_ready = False
        self.camera_ready = False

        self.retries = 0
        self.max_retries = 3
        self.last_visited = ''
        self.state_start_time = time.time()

        # ---- Metricas experimentales (Secciones 2.5 y 7) ----
        self.run_start_time = None
        self.run_start_sim = None
        self.total_distance = 0.0
        self.last_x = self.last_y = None
        self.visited_count = 0
        self.base_returns = 0
        self.replan_count = 0
        self.final_distances = []
        self.obj_metrics = {}          # clase -> dict por objeto
        self.min_clearance = float('inf')
        self.contact_events = 0
        self._in_contact = False

        # ---- ROS ----
        latched = QoSProfile(depth=1, durability=DurabilityPolicy.TRANSIENT_LOCAL)
        self.pub_cmd = self.create_publisher(Twist, '/cmd_vel', 10)
        self.pub_fsm_marker = self.create_publisher(Marker, '/fsm_state_marker', 10)
        self.pub_path = self.create_publisher(Path, '/planned_path', latched)
        self.pub_grid = self.create_publisher(OccupancyGrid, '/occupancy_grid', latched)
        self.create_subscription(Odometry, '/odom', self.odom_callback, 10)
        self.create_subscription(MarkerArray, '/detected_objects_markers', self.markers_callback, 10)
        self.create_subscription(CameraInfo, '/overhead_camera/camera_info', self.camera_callback, 10)
        self.tf_buffer = tf2_ros.Buffer()
        self.tf_listener = tf2_ros.TransformListener(self.tf_buffer, self)

        leg_topics = [
            '/leg_l1_femur', '/leg_l2_femur', '/leg_l3_femur', '/leg_l4_femur',
            '/leg_r1_femur', '/leg_r2_femur', '/leg_r3_femur', '/leg_r4_femur'
        ]
        self.leg_pubs = [self.create_publisher(Float64, t, 10) for t in leg_topics]
        self.gait_phase = 0.0

        self.timer = self.create_timer(0.1, self.control_loop)   # ciclo de control a 10 Hz
        self.get_logger().info(
            f'Gestor de Tarea (FSM + planificador A*) iniciado. Orden de objetivos: '
            f'{self.target_order} | radio de llegada {self.arrival_radius} m')

    # ------------------------------------------------------------------ utilidades
    def now_s(self):
        """Tiempo del reloj del nodo (simulado si use_sim_time)."""
        return self.get_clock().now().nanoseconds * 1e-9

    def collision_rects(self):
        rects = list(self.obstacles)
        rects += [(cx, cy, self.cube_size, self.cube_size, 0.0)
                  for cx, cy in self.detected_objects.values()]
        return rects

    # ------------------------------------------------------------------ callbacks
    def odom_callback(self, msg: Odometry):
        self.x = msg.pose.pose.position.x
        self.y = msg.pose.pose.position.y
        q = msg.pose.pose.orientation
        siny_cosp = 2.0 * (q.w * q.z + q.x * q.y)
        cosy_cosp = 1.0 - 2.0 * (q.y * q.y + q.z * q.z)
        self.yaw = math.atan2(siny_cosp, cosy_cosp)

        if self.last_x is not None:
            self.total_distance += math.hypot(self.x - self.last_x, self.y - self.last_y)
        self.last_x, self.last_y = self.x, self.y
        self.odom_ready = True

        # Holgura real de la huella a obstaculos y cubos; "contacto" = holgura < 3 cm
        clr = footprint_clearance(self.x, self.y, self.yaw, self.collision_rects())
        self.min_clearance = min(self.min_clearance, clr)
        if clr < 0.03 and not self._in_contact:
            self.contact_events += 1
            self._in_contact = True
            self.get_logger().warn(f'Contacto con un obstáculo (holgura {clr:.3f} m).')
        elif clr > 0.08:
            self._in_contact = False

    def markers_callback(self, msg: MarkerArray):
        for m in msg.markers:
            self.detected_objects[m.ns] = (m.pose.position.x, m.pose.position.y)

    def camera_callback(self, msg: CameraInfo):
        self.camera_ready = True

    def tf_ok(self):
        try:
            return bool(self.tf_buffer.can_transform('odom', 'base_link', Time()))
        except Exception:  # noqa
            return False

    # ------------------------------------------------------------------ marcadores / RViz
    def animate_legs(self, speed):
        if abs(speed) < 0.02:
            return
        self.gait_phase += 0.5
        # l1, r2, l3, r4 en fase; r1, l2, r3, l4 en contrafase
        phases = [1.0, -1.0, 1.0, -1.0, -1.0, 1.0, -1.0, 1.0]
        for i, pub in enumerate(self.leg_pubs):
            msg = Float64()
            msg.data = 0.22 * math.sin(self.gait_phase) * phases[i]
            pub.publish(msg)

    def publish_fsm_marker(self):
        m = Marker()
        m.header.frame_id = 'base_link'
        m.header.stamp = self.get_clock().now().to_msg()
        m.ns = 'fsm_status'
        m.id = 0
        m.type = Marker.TEXT_VIEW_FACING
        m.action = Marker.ADD
        m.pose.position.z = 0.65
        m.pose.orientation.w = 1.0
        m.scale.z = 0.18
        m.color.r, m.color.g, m.color.b, m.color.a = 0.0, 1.0, 0.8, 1.0
        idx = self.current_target_idx
        target = self.target_order[idx] if idx < len(self.target_order) else 'NONE'
        m.text = (f'FSM: {self.state} | Obj: {target} '
                  f'({self.visited_count}/{len(self.target_order)})')
        self.pub_fsm_marker.publish(m)

    def publish_path(self):
        msg = Path()
        msg.header.frame_id = 'odom'
        msg.header.stamp = self.get_clock().now().to_msg()
        for wx, wy in (self.path or []):
            ps = PoseStamped()
            ps.header = msg.header
            ps.pose.position.x, ps.pose.position.y = float(wx), float(wy)
            ps.pose.orientation.w = 1.0
            msg.poses.append(ps)
        self.pub_path.publish(msg)

    def publish_grid(self, planner):
        g = OccupancyGrid()
        g.header.frame_id = 'odom'
        g.header.stamp = self.get_clock().now().to_msg()
        g.info.resolution = float(planner.res)
        g.info.width, g.info.height = planner.nx, planner.ny
        g.info.origin.position.x = planner.xmin - planner.res / 2.0
        g.info.origin.position.y = planner.ymin - planner.res / 2.0
        g.info.origin.orientation.w = 1.0
        g.data = planner.occupancy_data()
        self.pub_grid.publish(g)

    # ------------------------------------------------------------------ navegacion
    @staticmethod
    def wrap(a):
        return math.atan2(math.sin(a), math.cos(a))

    def follow_path_cmd(self):
        """Seguidor de ruta: gira en sitio solo si el error de rumbo es grande."""
        wx, wy = self.path[self.wp_idx]
        if math.hypot(wx - self.x, wy - self.y) < 0.3 and self.wp_idx < len(self.path) - 1:
            self.wp_idx += 1
            wx, wy = self.path[self.wp_idx]
        err = self.wrap(math.atan2(wy - self.y, wx - self.x) - self.yaw)
        cmd = Twist()
        if abs(err) > 0.9:
            cmd.angular.z = max(-0.7, min(0.7, 1.5 * err))
        else:
            cmd.linear.x = 0.45 * max(0.3, 1.0 - abs(err) / 0.9)
            cmd.angular.z = max(-0.8, min(0.8, 1.8 * err))
        self.get_logger().info(
            f'pos=({self.x:.2f},{self.y:.2f}) yaw={self.yaw:.2f} wp={self.wp_idx}/{len(self.path) - 1} '
            f'err={err:.2f} v={cmd.linear.x:.2f} w={cmd.angular.z:.2f}',
            throttle_duration_sec=1.0)
        return cmd

    def make_planner(self, exclude=()):
        """Planificador con los obstaculos fijos + los cubos (menos los de `exclude`)."""
        rects = list(self.obstacles)
        for cls, (cx, cy) in self.detected_objects.items():
            if cls not in exclude:
                rects.append((cx, cy, self.cube_size, self.cube_size, 0.0, self.cube_inflation))
        planner = GridPlanner(rects, self.map_bounds, inflation=self.inflation)
        self.publish_grid(planner)
        return planner

    def start_progress(self):
        self.progress_ref = (time.time(), self.x, self.y)

    def navigate_step(self):
        """Avanza un tick sobre self.path. Devuelve 'ok', 'atasco' o 'timeout'."""
        cmd = self.follow_path_cmd()
        self.animate_legs(max(abs(cmd.linear.x), abs(cmd.angular.z)))
        self.pub_cmd.publish(cmd)
        t0, x0, y0 = self.progress_ref
        if time.time() - t0 > 6.0:
            if math.hypot(self.x - x0, self.y - y0) < 0.1 and abs(cmd.linear.x) > 0.0:
                return 'atasco'
            self.progress_ref = (time.time(), self.x, self.y)
        if time.time() - self.state_start_time > 90.0:
            return 'timeout'
        return 'ok'

    def plan_return_to_base(self):
        """Ruta libre de colisiones de vuelta a la base (el cubo recien visitado ya no estorba)."""
        self.returning = True
        planner = self.make_planner(exclude=(self.last_visited,))
        self.path = planner.plan((self.x, self.y), self.base, self.base_radius - 0.1)
        if self.path is None:
            self.replan_count += 1
            self.get_logger().warn('Sin ruta libre de regreso a la base.')
            self.change_state('RECUPERACIÓN')
            return
        self.publish_path()
        self.wp_idx = 1 if len(self.path) > 1 else 0
        self.start_progress()
        self.get_logger().info(
            f'Ruta de regreso a base con {len(self.path)} waypoints '
            f'({path_length(self.path):.2f} m): {[(round(a, 2), round(b, 2)) for a, b in self.path]}')
        self.change_state('REGRESAR_BASE')

    # ------------------------------------------------------------------ FSM
    def change_state(self, new_state):
        self.get_logger().info(f'Transición FSM: {self.state} -> {new_state}')
        if new_state == 'RECUPERACIÓN':
            self.retries += 1          # una vez por entrada (no en cada tick de 10 Hz)
        self.state = new_state
        self.state_start_time = time.time()

    def stop(self):
        self.pub_cmd.publish(Twist())

    def record(self, cls):
        """Registro de metricas del objeto `cls` (se crea al primer intento)."""
        return self.obj_metrics.setdefault(cls, {
            'clase': cls, 'resultado': 'pendiente', 'intentos': 0, 't0': None, 'len0': None,
            'tiempo_s': None, 'ruta_m': None, 'dist_final_m': None,
            'dist_cubo_real_m': None, 'ruta_planeada_m': None})

    def control_loop(self):
        self.publish_fsm_marker()
        cmd = Twist()

        if self.state == 'INICIO':
            # Pose inicial y verificacion de sensores. Bloquean: odometria y alguna deteccion
            # (implica que llega la imagen). camera_info y TF se reportan como aviso.
            ok_odom, ok_det = self.odom_ready, len(self.detected_objects) > 0
            if ok_odom and ok_det:
                self.run_start_time = time.time()
                self.run_start_sim = self.now_s()
                self.get_logger().info(
                    f'Sensores verificados: odometría={ok_odom} detecciones={sorted(self.detected_objects)} '
                    f'camera_info={self.camera_ready} TF(odom->base_link)={self.tf_ok()} '
                    f'| pose inicial=({self.x:.2f},{self.y:.2f})')
                if not self.camera_ready:
                    self.get_logger().warn('camera_info no recibido: la percepción usa intrínsecos teóricos.')
                self.change_state('DETECTAR')
            else:
                missing = [n for n, v in (('odometría', ok_odom), ('detecciones', ok_det)) if not v]
                self.get_logger().info(f'INICIO: esperando sensores {missing}...', throttle_duration_sec=3.0)
                if time.time() - self.state_start_time > 30.0:
                    self.fail_cause = f'sensores no disponibles tras 30 s: {missing}'
                    self.get_logger().error(self.fail_cause)
                    self.change_state('FIN')

        elif self.state == 'DETECTAR':
            # Camara cenital fija: ve toda la mesa, NO hace falta girar para buscar.
            if self.current_target_idx >= len(self.target_order):
                self.change_state('FIN')
                return
            target_cls = self.target_order[self.current_target_idx]
            if target_cls in self.detected_objects:
                tx, ty = self.detected_objects[target_cls]
                self.get_logger().info(f'Objetivo [{target_cls}] localizado en ({tx:.2f}, {ty:.2f})')
                # Ruta NUEVA desde donde esta (la base) hacia el cubo; los demas cubos son obstaculos
                planner = self.make_planner(exclude=(target_cls,))
                self.path = planner.plan((self.x, self.y), (tx, ty), self.arrival_radius - 0.08)
                rec = self.record(target_cls)
                rec['intentos'] += 1
                if self.path is None:
                    self.replan_count += 1
                    self.get_logger().warn(f'Sin ruta libre hacia [{target_cls}].')
                    self.change_state('RECUPERACIÓN')
                    return
                if rec['t0'] is None:
                    rec['t0'], rec['len0'] = self.now_s(), self.total_distance
                rec['ruta_planeada_m'] = path_length(self.path)
                self.publish_path()
                self.wp_idx = 1 if len(self.path) > 1 else 0
                self.start_progress()
                self.get_logger().info(
                    f'Ruta A* con {len(self.path)} waypoints ({rec["ruta_planeada_m"]:.2f} m): '
                    f'{[(round(a, 2), round(b, 2)) for a, b in self.path]}')
                self.change_state('PLANIFICAR_Y_NAVEGAR')
            else:
                self.get_logger().info(
                    f'Esperando [{target_cls}]. Detectados hasta ahora: {list(self.detected_objects)} | '
                    f'odom_ready={self.odom_ready} pos=({self.x:.2f},{self.y:.2f})',
                    throttle_duration_sec=2.0)
                if time.time() - self.state_start_time > 10.0:
                    self.get_logger().warn(f'Timeout esperando detección de [{target_cls}].')
                    self.change_state('RECUPERACIÓN')

        elif self.state == 'PLANIFICAR_Y_NAVEGAR':
            target_cls = self.target_order[self.current_target_idx]
            tx, ty = self.detected_objects[target_cls]
            dist = math.hypot(tx - self.x, ty - self.y)

            if dist <= self.arrival_radius:
                self.stop()
                self.change_state('LLEGADA')
                return

            res = self.navigate_step()
            if res == 'atasco':
                self.get_logger().warn('Atasco detectado.')
                self.replan_count += 1
                self.stop()
                self.change_state('RECUPERACIÓN')
            elif res == 'timeout':
                self.get_logger().warn('Tiempo agotado en navegación.')
                self.stop()
                self.change_state('RECUPERACIÓN')
            return

        elif self.state == 'LLEGADA':
            # VERIFICAR: la distancia al objeto debe ser menor al radio de llegada.
            target_cls = self.target_order[self.current_target_idx]
            tx, ty = self.detected_objects[target_cls]
            dist = math.hypot(tx - self.x, ty - self.y)
            rec = self.record(target_cls)
            if dist > self.arrival_radius + 0.05:
                self.get_logger().warn(f'Llegada NO verificada a [{target_cls}]: {dist:.2f} m.')
                self.replan_count += 1
                self.change_state('RECUPERACIÓN')
                return
            gt = sc.GROUND_TRUTH.get(target_cls)
            rec.update(resultado='llegada', dist_final_m=dist,
                       dist_cubo_real_m=math.hypot(gt[0] - self.x, gt[1] - self.y) if gt else None,
                       tiempo_s=self.now_s() - rec['t0'], ruta_m=self.total_distance - rec['len0'])
            self.final_distances.append(dist)
            self.visited_count += 1
            self.retries = 0
            self.get_logger().info(
                f'¡Llegada confirmada al cubo [{target_cls}]! dist={dist:.3f} m '
                f'(<= {self.arrival_radius} m) t={rec["tiempo_s"]:.1f} s ruta={rec["ruta_m"]:.2f} m')
            self.last_visited = target_cls
            self.current_target_idx += 1
            self.change_state('RETROCEDER')

        elif self.state == 'RETROCEDER':
            # El cubo tiene colision y la cola del robot (~0.8 m) lo barreria al girar en sitio.
            # Se retrocede en linea recta hasta quedar a >= clear_dist del cubo.
            cx, cy = self.detected_objects[self.last_visited]
            if math.hypot(cx - self.x, cy - self.y) >= self.clear_dist or \
                    time.time() - self.state_start_time > 6.0:
                self.stop()
                self.plan_return_to_base()
                return
            cmd.linear.x = -0.25
            self.animate_legs(abs(cmd.linear.x))

        elif self.state == 'REGRESAR_BASE':
            # Tras cada color regresa a la base y de ahi se traza una ruta nueva al siguiente
            if math.hypot(self.base[0] - self.x, self.base[1] - self.y) <= self.base_radius:
                self.stop()
                self.base_returns += 1
                self.returning = False
                self.retries = 0
                self.get_logger().info(f'En la base ({self.base_returns} regresos). Se traza nueva ruta.')
                self.change_state('DETECTAR' if self.current_target_idx < len(self.target_order) else 'FIN')
                return
            res = self.navigate_step()
            if res != 'ok':
                self.get_logger().warn(f'Regreso a base fallido ({res}).')
                self.replan_count += 1
                self.stop()
                self.change_state('RECUPERACIÓN')
            return

        elif self.state == 'RECUPERACIÓN':
            # Detenida 1.5 s (NO retrocede: la panza cuelga hacia atras y puede caer de la mesa)
            if time.time() - self.state_start_time > 1.5:
                if self.returning:
                    if self.retries <= self.max_retries:
                        self.get_logger().info(
                            f'Recuperación: reintento {self.retries}/{self.max_retries} del regreso a base.')
                        self.plan_return_to_base()
                    else:
                        self.get_logger().error('No se pudo regresar a la base; se continúa desde la posición actual.')
                        self.returning = False
                        self.retries = 0
                        self.change_state('DETECTAR')
                elif self.retries <= self.max_retries:
                    self.get_logger().info(
                        f'Recuperación: reintento {self.retries}/{self.max_retries}, replanificando.')
                    self.change_state('DETECTAR')
                else:
                    target_cls = self.target_order[self.current_target_idx]
                    self.get_logger().error(f'Descartando objeto [{target_cls}] tras {self.max_retries} fallos.')
                    self.record(target_cls)['resultado'] = 'descartado'
                    self.retries = 0
                    self.current_target_idx += 1
                    self.change_state('DETECTAR')

        elif self.state == 'FIN':
            self.stop()
            self.path = []
            self.publish_path()
            self.report()
            self.timer.cancel()
            return

        self.pub_cmd.publish(cmd)

    # ------------------------------------------------------------------ reporte
    def report(self):
        n = len(self.target_order)
        total_time = time.time() - self.run_start_time if self.run_start_time else 0.0
        sim_time = self.now_s() - self.run_start_sim if self.run_start_sim is not None else 0.0
        done = [r for r in self.obj_metrics.values() if r['resultado'] == 'llegada']
        avg_dist = float(np.mean(self.final_distances)) if self.final_distances else 0.0
        avg_gt = float(np.mean([r['dist_cubo_real_m'] for r in done if r['dist_cubo_real_m'] is not None])) \
            if done else 0.0
        avg_t = float(np.mean([r['tiempo_s'] for r in done])) if done else 0.0
        rate = 100.0 * self.visited_count / max(n, 1)
        dropped = [c for c, r in self.obj_metrics.items() if r['resultado'] == 'descartado']
        if dropped and self.fail_cause == 'completado':
            self.fail_cause = f'completado con objetos descartados: {dropped}'
        clr = self.min_clearance if self.min_clearance != float('inf') else float('nan')
        summary = {
            'resultado': self.fail_cause,
            'objetos_total': n, 'objetos_alcanzados': self.visited_count, 'tasa_llegada_pct': rate,
            'distancia_final_promedio_m': avg_dist, 'distancia_al_cubo_real_promedio_m': avg_gt,
            'umbral_llegada_m': self.arrival_radius,
            'tiempo_total_reloj_s': total_time, 'tiempo_total_sim_s': sim_time,
            'tiempo_medio_por_objeto_s': avg_t, 'longitud_trayectoria_m': self.total_distance,
            'regresos_a_base': self.base_returns, 'replanificaciones_atascos': self.replan_count,
            'contactos_con_obstaculos': self.contact_events, 'holgura_minima_m': clr,
        }
        self.get_logger().info(
            '\n================ REPORTE FINAL DE LA CORRIDA ================\n'
            f'Resultado                 : {summary["resultado"]}\n'
            f'Tasa de llegada a objetos : {self.visited_count}/{n} ({rate:.1f}%)\n'
            f'Distancia final promedio  : {avg_dist:.3f} m a la detección | {avg_gt:.3f} m al cubo real '
            f'(umbral: {self.arrival_radius} m)\n'
            f'Tiempo total              : {total_time:.2f} s reloj | {sim_time:.2f} s simulado\n'
            f'Tiempo medio por objeto   : {avg_t:.2f} s (solo ida)\n'
            f'Longitud de trayectoria   : {self.total_distance:.2f} m\n'
            f'Regresos a la base        : {self.base_returns}\n'
            f'Replanificaciones/atascos : {self.replan_count}\n'
            f'Contactos con obstáculos  : {self.contact_events} (holgura mínima {clr:.3f} m)\n'
            + ''.join(
                f'  - {c:<7} {r["resultado"]:<10} intentos={r["intentos"]} '
                + (f't={r["tiempo_s"]:.1f}s ruta={r["ruta_m"]:.2f}m dist={r["dist_final_m"]:.3f}m '
                   f'real={r["dist_cubo_real_m"]:.3f}m\n' if r['resultado'] == 'llegada' else '\n')
                for c, r in self.obj_metrics.items())
            + '=============================================================')
        self.save_results(summary)

    def save_results(self, summary):
        """Guarda run_report.json, object_metrics.csv y agrega una fila a runs_summary.csv."""
        try:
            os.makedirs(self.results_dir, exist_ok=True)
            with open(os.path.join(self.results_dir, 'run_report.json'), 'w') as fh:
                json.dump({'resumen': summary, 'objetos': self.obj_metrics}, fh, indent=2, default=str)
            cols = ['clase', 'resultado', 'intentos', 'tiempo_s', 'ruta_m', 'ruta_planeada_m',
                    'dist_final_m', 'dist_cubo_real_m']
            with open(os.path.join(self.results_dir, 'object_metrics.csv'), 'w', newline='') as fh:
                w = csv.DictWriter(fh, fieldnames=cols, extrasaction='ignore')
                w.writeheader()
                w.writerows(self.obj_metrics.values())
            path = os.path.join(self.results_dir, 'runs_summary.csv')
            new = not os.path.exists(path)
            with open(path, 'a', newline='') as fh:
                w = csv.DictWriter(fh, fieldnames=['fecha'] + list(summary))
                if new:
                    w.writeheader()
                w.writerow({'fecha': time.strftime('%Y-%m-%d %H:%M:%S'), **summary})
            self.get_logger().info(f'Resultados guardados en {self.results_dir}')
        except Exception as e:  # noqa
            self.get_logger().warn(f'No se pudieron guardar los resultados: {e!r}')


def main(args=None):
    rclpy.init(args=args)
    node = SpiderFSMPlannerNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    if rclpy.ok():
        rclpy.shutdown()
