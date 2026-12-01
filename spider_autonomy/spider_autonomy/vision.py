"""Vision pura (sin ROS): deteccion, clasificacion clasica (HSV) y con IA (MLP), pose por TF.

Se separa del nodo para poder probarla y evaluarla sin Gazebo
(ver ``evaluate_perception.py`` y ``test/test_vision.py``).
"""
import math
import time

import cv2
import numpy as np

from spider_autonomy.scenario import CLASSES, CUBE_SIZE

# ----------------------------------------------------------------------------------------
# Segmentacion por color (baseline clasico y generador de candidatos)
# ----------------------------------------------------------------------------------------
# Rangos HSV por clase. El rojo cruza 0/180 y por eso tiene dos rangos que se UNEN antes de
# limpiar la mascara (si no, un mismo cubo se parte en dos mitades y se pierde).
COLOR_RANGES = {
    'red': [(np.array([0, 70, 60]), np.array([10, 255, 255])),
            (np.array([165, 70, 60]), np.array([180, 255, 255]))],
    'yellow': [(np.array([22, 70, 60]), np.array([38, 255, 255]))],
    'green': [(np.array([42, 70, 60]), np.array([85, 255, 255]))],
    'blue': [(np.array([95, 70, 60]), np.array([135, 255, 255]))],
}
MIN_AREA, MAX_AREA = 25, 700     # px2: la cara superior del cubo mide ~115 px2 a 6 m de altura
MIN_FILL = 0.45                  # pixeles de la mascara / area de su caja (descarta anillos y trazos)
ASPECT_RANGE = (0.4, 2.5)        # la cara superior del cubo es ~cuadrada
_OPEN_KERNEL = np.ones((3, 3), np.uint8)


def expected_cube_area(fx, depth):
    """Area en pixeles de la cara superior del cubo a ``depth`` metros de la camara."""
    return (CUBE_SIZE * fx / depth) ** 2
AI_MIN_CONF = 0.55               # por debajo, la IA cede y se usa el resultado clasico


def circular_mean_hue(pix_bgr):
    """Matiz medio (0-180, escala OpenCV) de un arreglo (N,3) BGR, con media circular.

    El rojo cruza 0/180: una media aritmetica daria ~90 (azul).
    """
    hsv = cv2.cvtColor(pix_bgr.reshape(-1, 1, 3).astype(np.uint8), cv2.COLOR_BGR2HSV)
    ang = hsv[:, 0, 0].astype(float) * 2.0 * np.pi / 180.0
    mean = np.degrees(np.arctan2(np.mean(np.sin(ang)), np.mean(np.cos(ang)))) % 360.0
    return mean / 2.0


def hue_to_label(mean_h):
    """Umbrales de matiz del metodo clasico."""
    if mean_h < 15 or mean_h > 155:
        return 'red'
    if 18 <= mean_h <= 40:
        return 'yellow'
    if 41 <= mean_h <= 88:
        return 'green'
    if 90 <= mean_h <= 140:
        return 'blue'
    return 'unknown'


def classify_classic(pix_bgr):
    """Clasificador clasico: matiz medio de los pixeles del objeto + umbrales."""
    return hue_to_label(circular_mean_hue(pix_bgr))


# ----------------------------------------------------------------------------------------
# Componente de IA: clasificador MLP entrenado con datos sinteticos (IA-2)
# ----------------------------------------------------------------------------------------
BASE_RGB = {
    'red': (220, 30, 30),
    'green': (30, 210, 30),
    'blue': (30, 50, 235),
    'yellow': (235, 210, 30),
}
TABLE_RGB = np.array([140, 97, 56])   # color de la mesa: contamina los pixeles de borde


def synth_dataset(n_per_class=300, seed=42):
    """Dataset sintetico que varia posicion, iluminacion y textura.

    - textura/material: el color base del cubo varia (``albedo``).
    - iluminacion: factor global 0.4-1.3 y tinte de color por canal (``cast``).
    - posicion: la caja del objeto incluye pixeles de borde con el color de la mesa (``mix``).
    - sensor: ruido gaussiano.
    """
    rng = np.random.default_rng(seed)
    X, y = [], []
    for idx, cls in enumerate(CLASSES):
        base = np.array(BASE_RGB[cls], dtype=float)
        for _ in range(n_per_class):
            albedo = np.clip(base + rng.normal(0, 18, 3), 0, 255)
            light = rng.uniform(0.4, 1.3)
            cast = rng.uniform(0.92, 1.08, 3)
            mix = rng.uniform(0.0, 0.3) if rng.random() < 0.5 else 0.0
            rgb = albedo * light * cast
            rgb = (1.0 - mix) * rgb + mix * TABLE_RGB * light
            rgb = rgb + rng.normal(0, 8, 3)
            X.append(np.clip(rgb, 0, 255) / 255.0)
            y.append(idx)
    return np.array(X), np.array(y)


class AIColorClassifier:
    """MLP (16, 8) sobre el color RGB medio del objeto."""

    def __init__(self, seed=42, extra=None):
        from sklearn.neural_network import MLPClassifier
        X, y = synth_dataset(seed=seed)
        self.n_synthetic = len(X)
        self.n_gazebo = 0
        if extra is not None:                       # muestras reales capturadas en Gazebo
            Xe, ye = extra
            X = np.vstack([X, Xe])
            y = np.concatenate([y, ye])
            self.n_gazebo = len(Xe)
        t0 = time.perf_counter()
        self.clf = MLPClassifier(hidden_layer_sizes=(16, 8), max_iter=500, random_state=seed)
        self.clf.fit(X, y)
        self.train_time_s = time.perf_counter() - t0
        self.train_accuracy = float(self.clf.score(X, y))

    @staticmethod
    def features(pix_bgr):
        return np.mean(pix_bgr[:, ::-1], axis=0) / 255.0   # BGR -> RGB medio

    def predict_features(self, feat):
        probs = self.clf.predict_proba([feat])[0]
        k = int(np.argmax(probs))
        return CLASSES[int(self.clf.classes_[k])], float(probs[k])

    def predict(self, pix_bgr):
        return self.predict_features(self.features(pix_bgr))


# ----------------------------------------------------------------------------------------
# Deteccion
# ----------------------------------------------------------------------------------------
class Detection:
    """Una region candidata con la salida de ambos clasificadores."""

    __slots__ = ('hint', 'classic', 'ai', 'ai_prob', 'label', 'fallback', 'area', 'bbox',
                 'uc', 'vc', 'mean_rgb', 'mean_hue', 't_classic_ms', 't_ai_ms')


class CubeDetector:
    """Segmenta por color y clasifica cada region con el metodo clasico y con la IA."""

    def __init__(self, ai):
        self.ai = ai

    def detect(self, frame_bgr):
        hsv = cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2HSV)
        out = []
        for hint, ranges in COLOR_RANGES.items():
            mask = np.zeros(hsv.shape[:2], np.uint8)
            for lower, upper in ranges:
                mask |= cv2.inRange(hsv, lower, upper)
            # La apertura elimina el "anillo" de 1-2 px que el suavizado de bordes produce
            # alrededor de un cubo (p. ej. verde->mesa pasa por tonos amarillos) y el ruido.
            mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, _OPEN_KERNEL)
            contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            for cnt in contours:
                x, y, w, h = cv2.boundingRect(cnt)
                roi = frame_bgr[y:y + h, x:x + w]
                pix = roi[mask[y:y + h, x:x + w] > 0]     # solo pixeles del objeto
                area = len(pix)                           # area = pixeles reales, no el contorno
                if area < MIN_AREA or area > MAX_AREA:
                    continue
                if area / float(w * h) < MIN_FILL or not (
                        ASPECT_RANGE[0] <= w / float(h) <= ASPECT_RANGE[1]):
                    continue
                d = Detection()
                d.hint, d.area, d.bbox = hint, float(area), (x, y, w, h)
                d.uc, d.vc = x + w / 2.0, y + h / 2.0
                d.mean_rgb = self.ai.features(pix)
                d.mean_hue = circular_mean_hue(pix)

                t0 = time.perf_counter()
                d.classic = classify_classic(pix)
                d.t_classic_ms = (time.perf_counter() - t0) * 1000.0

                t1 = time.perf_counter()
                d.ai, d.ai_prob = self.ai.predict_features(d.mean_rgb)
                d.t_ai_ms = (time.perf_counter() - t1) * 1000.0

                # IA como decision principal; si duda, cede al metodo clasico
                d.fallback = d.ai_prob < AI_MIN_CONF
                d.label = d.classic if d.fallback and d.classic in CLASSES else (
                    d.hint if d.fallback else d.ai)
                out.append(d)
        return out


def best_per_class(dets, expected_area=None):
    """Un solo cubo por clase.

    Con ``expected_area`` se elige la region cuya area se parece mas a la de un cubo (en escala
    logaritmica); sin ella, la de mayor area. Asi un falso positivo grande o pequeno no
    desplaza al cubo real.
    """
    def score(d):
        if expected_area:
            return -abs(math.log(max(d.area, 1.0) / expected_area))
        return d.area
    best = {}
    for d in dets:
        if d.label not in best or score(d) > score(best[d.label]):
            best[d.label] = d
    return best


# ----------------------------------------------------------------------------------------
# Geometria: pixel -> mundo usando la transformacion camara -> odom (TF2)
# ----------------------------------------------------------------------------------------
def rpy_to_matrix(roll, pitch, yaw):
    cr, sr = math.cos(roll), math.sin(roll)
    cp, sp = math.cos(pitch), math.sin(pitch)
    cy, sy = math.cos(yaw), math.sin(yaw)
    rx = np.array([[1, 0, 0], [0, cr, -sr], [0, sr, cr]])
    ry = np.array([[cp, 0, sp], [0, 1, 0], [-sp, 0, cp]])
    rz = np.array([[cy, -sy, 0], [sy, cy, 0], [0, 0, 1]])
    return rz @ ry @ rx


def quat_to_matrix(x, y, z, w):
    n = math.sqrt(x * x + y * y + z * z + w * w) or 1.0
    x, y, z, w = x / n, y / n, z / n, w / n
    return np.array([
        [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
    ])


def backproject_to_plane(u, v, fx, fy, cx, cy, rot, trans, plane_z):
    """Intersecta el rayo del pixel (u, v) con el plano horizontal z = plane_z.

    ``rot`` y ``trans`` son la transformacion marco-camara-optico -> marco-fijo (odom) que
    entrega TF2. Con el plano de la cara superior del cubo (z = CUBE_SIZE) se obtiene su
    posicion (x, y) en el marco fijo, sin suponer nada sobre la orientacion de la camara.
    """
    ray_cam = np.array([(u - cx) / fx, (v - cy) / fy, 1.0])
    ray = rot @ ray_cam
    if abs(ray[2]) < 1e-9:
        return None
    s = (plane_z - trans[2]) / ray[2]
    if s <= 0:
        return None
    return np.asarray(trans) + s * ray


def project_world(point, fx, fy, cx, cy, rot, trans):
    """Inversa de ``backproject_to_plane``: punto del mundo -> pixel (u, v) o None."""
    p_cam = rot.T @ (np.asarray(point, dtype=float) - np.asarray(trans))
    if p_cam[2] <= 1e-6:
        return None
    return fx * p_cam[0] / p_cam[2] + cx, fy * p_cam[1] / p_cam[2] + cy


# ----------------------------------------------------------------------------------------
# Estadisticas de la comparacion clasico vs IA
# ----------------------------------------------------------------------------------------
class ComparisonStats:
    """Acumula exactitud, tiempos, matriz de confusion, errores de pose y casos de falla."""

    MAX_FAILURES = 25

    def __init__(self):
        self.n = 0
        self.ok = {'classic': 0, 'ai': 0, 'pipeline': 0}
        self.times = {'classic': [], 'ai': []}
        self.confusion = {m: {} for m in ('classic', 'ai')}
        self.failures = []
        self.fallbacks = 0
        self.pos_err = {c: [] for c in CLASSES}
        self.frames = 0
        self.frames_full = 0                       # cuadros donde se vieron los 4 cubos
        self.per_class_seen = {c: 0 for c in CLASSES}

    def add_detection(self, det, truth, pos_err=None, context=''):
        """Registra una deteccion cuya clase real (``truth``) se conoce."""
        self.n += 1
        self.times['classic'].append(det.t_classic_ms)
        self.times['ai'].append(det.t_ai_ms)
        self.fallbacks += int(det.fallback)
        for name, pred in (('classic', det.classic), ('ai', det.ai), ('pipeline', det.label)):
            self.ok[name] += int(pred == truth)
            if name != 'pipeline':
                row = self.confusion[name].setdefault(truth, {})
                row[pred] = row.get(pred, 0) + 1
        if pos_err is not None and truth in self.pos_err:
            self.pos_err[truth].append(pos_err)
        if (det.classic != truth or det.ai != truth) and len(self.failures) < self.MAX_FAILURES:
            self.failures.append({
                'ctx': context, 'truth': truth, 'classic': det.classic, 'ai': det.ai,
                'ai_prob': round(det.ai_prob, 3),
                'rgb': [round(float(v), 3) for v in det.mean_rgb],
                'hue': round(float(det.mean_hue), 1)})

    def add_frame(self, found_classes):
        self.frames += 1
        for c in found_classes:
            self.per_class_seen[c] += 1
        self.frames_full += int(all(c in found_classes for c in CLASSES))

    @staticmethod
    def _t(v):
        if not v:
            return {'mean': 0.0, 'std': 0.0, 'p95': 0.0}
        a = np.array(v)
        return {'mean': float(a.mean()), 'std': float(a.std()), 'p95': float(np.percentile(a, 95))}

    def report(self):
        n = max(self.n, 1)
        fr = max(self.frames, 1)
        err = [e for v in self.pos_err.values() for e in v]
        return {
            'detecciones_evaluadas': self.n,
            'exactitud_clasico': self.ok['classic'] / n,
            'exactitud_ia': self.ok['ai'] / n,
            'exactitud_pipeline_ia_con_respaldo': self.ok['pipeline'] / n,
            'ia_cedio_al_clasico': self.fallbacks,
            'tiempo_clasico_ms': self._t(self.times['classic']),
            'tiempo_ia_ms': self._t(self.times['ai']),
            'cuadros': self.frames,
            'tasa_deteccion_4_cubos': self.frames_full / fr,
            'tasa_deteccion_por_clase': {c: self.per_class_seen[c] / fr for c in CLASSES},
            'error_pose_m': {'media': float(np.mean(err)) if err else None,
                             'max': float(np.max(err)) if err else None,
                             'n': len(err)},
            'matriz_confusion': self.confusion,
            'casos_de_falla': self.failures,
        }
