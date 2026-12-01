"""Nodo de percepcion: deteccion + clasificacion (HSV clasico vs MLP) + pose por TF2.

Flujo por imagen:
  1. ``vision.CubeDetector`` segmenta por color y clasifica cada region con los DOS metodos.
  2. Cada deteccion (pixel) se proyecta al plano de la cara superior del cubo usando la
     transformacion ``odom <- overhead_camera_optical_frame`` leida del arbol TF2 y los
     intrinsecos de ``camera_info`` (rayo-plano, ver ``vision.backproject_to_plane``).
  3. Se publican marcadores (RViz/FSM), un frame TF ``object_<color>`` por objeto y la imagen
     de depuracion. Si se conoce la verdad (``scenario.GROUND_TRUTH``) se acumulan metricas
     de exactitud, tiempo y error de pose para el reporte (Seccion 6 del proyecto).
"""
import json
import math
import os

import cv2
import numpy as np
import rclpy
import tf2_ros
from cv_bridge import CvBridge
from geometry_msgs.msg import TransformStamped
from rclpy.node import Node
from rclpy.time import Time
from sensor_msgs.msg import CameraInfo, Image
from visualization_msgs.msg import Marker, MarkerArray

from spider_autonomy import scenario as sc
from spider_autonomy import vision as vz

MATCH_RADIUS = 0.35      # m: deteccion <-> cubo real (solo para evaluar)
MARKER_RGB = {'red': (1.0, 0.0, 0.0), 'green': (0.0, 1.0, 0.0),
              'blue': (0.0, 0.0, 1.0), 'yellow': (1.0, 1.0, 0.0)}


class SpiderPerceptionNode(Node):
    def __init__(self):
        super().__init__('spider_perception_node')
        self.declare_parameter('results_dir', os.path.expanduser('~/spider_results'))
        self.declare_parameter('capture_dataset', False)
        self.declare_parameter('evaluate_with_ground_truth', True)
        self.results_dir = str(self.get_parameter('results_dir').value)
        self.capture = bool(self.get_parameter('capture_dataset').value)
        self.use_gt = bool(self.get_parameter('evaluate_with_ground_truth').value)
        os.makedirs(self.results_dir, exist_ok=True)
        self.samples_path = os.path.join(self.results_dir, 'gazebo_samples.npz')

        self.bridge = CvBridge()
        self.fx, self.fy, self.cx, self.cy = sc.default_intrinsics()
        self.camera_info_ok = False

        # --- IA: MLP entrenado con datos sinteticos (+ muestras de Gazebo si existen) ---
        extra = None
        if os.path.exists(self.samples_path):
            try:
                d = np.load(self.samples_path)
                extra = (d['X'], d['y'])
            except Exception as e:  # noqa
                self.get_logger().warn(f'No se pudo leer {self.samples_path}: {e!r}')
        self.ai = vz.AIColorClassifier(extra=extra)
        self.detector = vz.CubeDetector(self.ai)
        self.get_logger().info(
            f'MLP entrenado en {self.ai.train_time_s:.2f} s con {self.ai.n_synthetic} muestras '
            f'sinteticas + {self.ai.n_gazebo} de Gazebo (exactitud entrenamiento '
            f'{self.ai.train_accuracy:.3f}).')

        # --- TF2: arbol completo (camara estatica + odometria + robot_state_publisher) ---
        self.tf_buffer = tf2_ros.Buffer()
        self.tf_listener = tf2_ros.TransformListener(self.tf_buffer, self)
        self.tf_broadcaster = tf2_ros.TransformBroadcaster(self)
        self.tf_source = 'sin_usar'
        self._fallback = (vz.rpy_to_matrix(*sc.CAM_RPY), np.array([sc.CAM_X, sc.CAM_Y, sc.CAM_Z]))

        self.sub_img = self.create_subscription(
            Image, '/overhead_camera/image_raw', self.image_callback, 10)
        self.sub_info = self.create_subscription(
            CameraInfo, '/overhead_camera/camera_info', self.info_callback, 10)
        self.pub_markers = self.create_publisher(MarkerArray, '/detected_objects_markers', 10)
        self.pub_debug_img = self.create_publisher(Image, '/perception/debug_image', 10)

        # Republicacion periodica para que la FSM no pierda objetos ocultos por la arana
        self.latest_markers = MarkerArray()
        self.create_timer(0.2, self.publish_markers_timer)

        self.stats = vz.ComparisonStats()
        self.false_positives = 0
        self.samples = {'X': [], 'hue': [], 'y': []}
        self._saved_samples = 0
        self.create_timer(5.0, self.log_comparison_metrics)
        self.get_logger().info('Percepción Cenital (CV clásico + IA MLP, pose por TF2) activa.')

    # ------------------------------------------------------------------ TF2 / camara
    def info_callback(self, msg: CameraInfo):
        if msg.k[0] > 0:
            self.fx, self.cx, self.fy, self.cy = msg.k[0], msg.k[2], msg.k[4], msg.k[5]
            self.camera_info_ok = True

    def camera_pose(self):
        """(R, t) de ``odom <- overhead_camera_optical_frame`` desde TF2 (respaldo: escenario)."""
        try:
            tf = self.tf_buffer.lookup_transform('odom', sc.CAM_FRAME, Time())
            q, t = tf.transform.rotation, tf.transform.translation
            self.tf_source = 'tf2'
            return vz.quat_to_matrix(q.x, q.y, q.z, q.w), np.array([t.x, t.y, t.z])
        except Exception as e:  # noqa
            self.tf_source = 'respaldo_scenario'
            self.get_logger().warn(f'TF {sc.CAM_FRAME} no disponible ({e!r}); uso el escenario.',
                                   throttle_duration_sec=5.0)
            return self._fallback

    # ------------------------------------------------------------------ imagen
    def publish_markers_timer(self):
        if self.latest_markers.markers:
            self.pub_markers.publish(self.latest_markers)

    def image_callback(self, msg: Image):
        try:
            self._process_image(msg)
        except Exception as e:  # noqa
            self.get_logger().error(f'Error en image_callback: {e!r}', throttle_duration_sec=2.0)

    def _match_truth(self, x, y):
        """Cubo real mas cercano a (x, y): (clase, distancia) o (None, inf)."""
        best, dmin = None, float('inf')
        for cls, (gx, gy) in sc.GROUND_TRUTH.items():
            e = math.hypot(x - gx, y - gy)
            if e < dmin:
                best, dmin = cls, e
        return (best, dmin) if dmin <= MATCH_RADIUS else (None, dmin)

    def _process_image(self, msg: Image):
        frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        debug_frame = frame.copy()
        rot, trans = self.camera_pose()
        plane_z = sc.CUBE_SIZE                      # cara superior del cubo
        exp_area = vz.expected_cube_area(self.fx, float(trans[2]) - plane_z)

        dets = self.detector.detect(frame)
        world = {}                                  # id(det) -> (x, y) en odom
        for d in dets:
            p = vz.backproject_to_plane(d.uc, d.vc, self.fx, self.fy, self.cx, self.cy,
                                        rot, trans, plane_z)
            if p is not None:
                world[id(d)] = (float(p[0]), float(p[1]))
        best = vz.best_per_class([d for d in dets if id(d) in world], exp_area)

        # ---- metricas contra la verdad (solo evaluacion) ----
        if self.use_gt:
            found = set()
            for d in dets:
                if id(d) not in world:
                    continue
                truth, err = self._match_truth(*world[id(d)])
                if truth is None:
                    self.false_positives += 1
                    continue
                self.stats.add_detection(d, truth, err, context='gazebo')
                if self.capture and len(self.samples['y']) < 3000:
                    self.samples['X'].append(d.mean_rgb)
                    self.samples['hue'].append(d.mean_hue)
                    self.samples['y'].append(sc.CLASSES.index(truth))
            for cls, d in best.items():
                truth, _ = self._match_truth(*world[id(d)])
                if truth == cls:
                    found.add(cls)
            self.stats.add_frame(found)

        # ---- publicacion ----
        marker_array = MarkerArray()
        stamp = self.get_clock().now().to_msg()
        for marker_id, (label, d) in enumerate(best.items()):
            ox, oy = world[id(d)]
            t_msg = TransformStamped()
            t_msg.header.stamp = stamp
            t_msg.header.frame_id = 'odom'
            t_msg.child_frame_id = f'object_{label}'
            t_msg.transform.translation.x = ox
            t_msg.transform.translation.y = oy
            t_msg.transform.translation.z = sc.CUBE_SIZE / 2.0
            t_msg.transform.rotation.w = 1.0
            self.tf_broadcaster.sendTransform(t_msg)

            m = Marker()
            m.header.frame_id = 'odom'
            m.header.stamp = stamp
            m.ns = label
            m.id = marker_id
            m.type = Marker.CUBE
            m.action = Marker.ADD
            m.pose.position.x = ox
            m.pose.position.y = oy
            m.pose.position.z = sc.CUBE_SIZE / 2.0
            m.pose.orientation.w = 1.0
            m.scale.x = m.scale.y = m.scale.z = sc.CUBE_SIZE
            m.color.r, m.color.g, m.color.b = MARKER_RGB[label]
            m.color.a = 0.9
            marker_array.markers.append(m)

            x, y, w, h = d.bbox
            disagree = d.classic != d.ai
            cv2.rectangle(debug_frame, (x, y), (x + w, y + h),
                          (0, 0, 255) if disagree else (0, 255, 0), 2)
            cv2.putText(debug_frame, f'{label} {d.ai_prob:.2f}', (x, max(y - 5, 12)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)

        self.get_logger().info(
            f'img {msg.width}x{msg.height} enc={msg.encoding} tf={self.tf_source} | '
            f'detectados: { {k: (round(world[id(v)][0], 2), round(world[id(v)][1], 2), int(v.area)) for k, v in best.items()} }',
            throttle_duration_sec=2.0)

        if marker_array.markers:
            self.latest_markers = marker_array
            self.pub_markers.publish(marker_array)
        self.pub_debug_img.publish(self.bridge.cv2_to_imgmsg(debug_frame, encoding='bgr8'))

    # ------------------------------------------------------------------ reporte
    def robot_frame_poses(self):
        """Pose de cada objeto en el marco del robot (TF2: base_footprint <- object_<color>)."""
        out = {}
        for cls in sc.CLASSES:
            try:
                tf = self.tf_buffer.lookup_transform('base_footprint', f'object_{cls}', Time())
                t = tf.transform.translation
                out[cls] = (round(math.hypot(t.x, t.y), 2), round(math.degrees(math.atan2(t.y, t.x))))
            except Exception:  # noqa
                pass
        return out

    def log_comparison_metrics(self):
        if self.stats.n == 0:
            return
        r = self.stats.report()
        self.get_logger().info(
            f"[MÉTRICAS PERCEPCIÓN] det={r['detecciones_evaluadas']} FP={self.false_positives} | "
            f"exactitud CV={r['exactitud_clasico']:.3f} IA={r['exactitud_ia']:.3f} | "
            f"tiempo CV={r['tiempo_clasico_ms']['mean']:.3f} ms IA={r['tiempo_ia_ms']['mean']:.3f} ms | "
            f"4 cubos en el cuadro: {r['tasa_deteccion_4_cubos']:.2f} | "
            f"error pose={r['error_pose_m']['media'] or 0:.3f} m | IA cedió {r['ia_cedio_al_clasico']}x")
        poses = self.robot_frame_poses()
        if poses:
            self.get_logger().info(f'Objetos en marco del robot (rango m, rumbo °): {poses}')
        r['falsos_positivos'] = self.false_positives
        r['tf_origen'] = self.tf_source
        r['camera_info_recibido'] = self.camera_info_ok
        r['ia_entrenamiento'] = {'sinteticas': self.ai.n_synthetic, 'gazebo': self.ai.n_gazebo,
                                 'tiempo_s': self.ai.train_time_s}
        try:
            with open(os.path.join(self.results_dir, 'perception_metrics.json'), 'w') as fh:
                json.dump(r, fh, indent=2, default=str)
            n = len(self.samples['y'])
            if self.capture and n != self._saved_samples:
                np.savez(self.samples_path, X=np.array(self.samples['X']),
                         hue=np.array(self.samples['hue']), y=np.array(self.samples['y']))
                self._saved_samples = n
                self.get_logger().info(f'{n} muestras de Gazebo guardadas en {self.samples_path}')
        except Exception as e:  # noqa
            self.get_logger().warn(f'No se pudo guardar métricas: {e!r}', throttle_duration_sec=30.0)


def main(args=None):
    rclpy.init(args=args)
    node = SpiderPerceptionNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    if rclpy.ok():
        rclpy.shutdown()
