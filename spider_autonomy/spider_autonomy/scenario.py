"""Datos del escenario: fuente unica para la FSM, la percepcion y el launch.

Deben coincidir con ``spider_description/worlds/spider_world.sdf``.
``test/test_scenario.py`` lo verifica automaticamente leyendo el SDF.
"""

# --- Camara cenital fija (eye-to-hand): pose en el mundo y TF estatico del launch ---
CAM_X, CAM_Y, CAM_Z = 2.5, 0.0, 6.0
CAM_FRAME = 'overhead_camera_optical_frame'
CAM_RPY = (-3.1416, 0.0, -1.5708)   # roll, pitch, yaw del TF estatico odom -> optical frame
IMG_W, IMG_H, HFOV = 320, 240, 1.15  # igual que el sensor del SDF

# --- Objetos ---
CUBE_SIZE = 0.25
CLASSES = ['red', 'green', 'blue', 'yellow']
# Posiciones de los cubos en el SDF. SOLO se usan para EVALUAR (error de pose, exactitud
# de clasificacion); ni la FSM ni el planificador las usan: ellos trabajan con la deteccion.
GROUND_TRUTH = {
    'red': (3.4, 1.7),
    'green': (3.4, -1.7),
    'blue': (4.8, 0.7),
    'yellow': (4.8, -0.7),
}

# --- Mesa y obstaculos fijos: (cx, cy, size_x, size_y, yaw) ---
TABLE = (2.5, 0.0, 8.5, 6.4)         # (cx, cy, size_x, size_y)
OBSTACLES = [
    (1.8, 0.0, 0.4, 2.8, 0.0),       # muro central: bloquea la recta base -> cubos
    (3.6, 0.0, 0.5, 0.5, 0.0),       # caja entre los cubos
]
BASE = (0.0, 0.0)                    # punto de salida/regreso (pose de aparicion en el launch)
MAP_BOUNDS = (-0.4, 5.4, -2.6, 2.6)  # (xmin, xmax, ymin, ymax) del centro de la arana


def default_intrinsics():
    """Intrinsecos teoricos del sensor (se sustituyen por camera_info cuando llega)."""
    import math
    fx = IMG_W / (2.0 * math.tan(HFOV / 2.0))
    return fx, fx, IMG_W / 2.0, IMG_H / 2.0   # fx, fy, cx, cy
