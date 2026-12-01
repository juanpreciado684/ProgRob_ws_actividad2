"""Pruebas de la vision pura (sin ROS ni Gazebo)."""
import math

import numpy as np

from spider_autonomy import scenario as sc
from spider_autonomy import vision as vz
from spider_autonomy.evaluate_perception import camera_model, render_scene


def test_backprojection_matches_known_geometry_and_roundtrips():
    fx, fy, cx, cy, rot, trans = camera_model()
    # el centro de la imagen cae justo debajo de la camara
    p = vz.backproject_to_plane(cx, cy, fx, fy, cx, cy, rot, trans, sc.CUBE_SIZE)
    assert abs(p[0] - sc.CAM_X) < 1e-3 and abs(p[1] - sc.CAM_Y) < 1e-3 and abs(p[2] - sc.CUBE_SIZE) < 1e-9
    # formula historica del proyecto: obj_x = CAM_X - y_cam, obj_y = CAM_Y - x_cam
    depth = sc.CAM_Z - sc.CUBE_SIZE
    u, v = cx + 40.0, cy - 25.0
    p = vz.backproject_to_plane(u, v, fx, fy, cx, cy, rot, trans, sc.CUBE_SIZE)
    assert abs(p[0] - (sc.CAM_X - (v - cy) * depth / fy)) < 2e-3
    assert abs(p[1] - (sc.CAM_Y - (u - cx) * depth / fx)) < 2e-3
    # ida y vuelta
    for gx, gy in sc.GROUND_TRUTH.values():
        uv = vz.project_world((gx, gy, sc.CUBE_SIZE), fx, fy, cx, cy, rot, trans)
        q = vz.backproject_to_plane(*uv, fx, fy, cx, cy, rot, trans, sc.CUBE_SIZE)
        assert math.hypot(q[0] - gx, q[1] - gy) < 1e-6


def test_quaternion_and_rpy_agree():
    r = vz.rpy_to_matrix(*sc.CAM_RPY)
    roll, pitch, yaw = sc.CAM_RPY
    cr, sr, cp, sp, cy, sy = (math.cos(roll / 2), math.sin(roll / 2), math.cos(pitch / 2),
                              math.sin(pitch / 2), math.cos(yaw / 2), math.sin(yaw / 2))
    q = (sr * cp * cy - cr * sp * sy, cr * sp * cy + sr * cp * sy,
         cr * cp * sy - sr * sp * cy, cr * cp * cy + sr * sp * sy)
    assert np.allclose(r, vz.quat_to_matrix(*q), atol=1e-6)


def test_classic_and_ai_classify_pure_colors():
    ai = vz.AIColorClassifier()
    for cls, rgb in vz.BASE_RGB.items():
        pix = np.tile(np.array(rgb[::-1], np.uint8), (30, 1))      # BGR
        assert vz.classify_classic(pix) == cls
        assert ai.predict(pix.astype(float))[0] == cls


def test_detector_finds_four_cubes_with_small_pose_error():
    rng = np.random.default_rng(0)
    cam = camera_model()
    fx, fy, cx, cy, rot, trans = cam
    det = vz.CubeDetector(vz.AIColorClassifier())
    for _ in range(5):
        img = render_scene(rng, cam, dict(sc.GROUND_TRUTH), 1.0, (1, 1, 1), 4)
        best = vz.best_per_class(det.detect(img), vz.expected_cube_area(fx, sc.CAM_Z - sc.CUBE_SIZE))
        assert set(best) == set(sc.CLASSES)
        for cls, d in best.items():
            p = vz.backproject_to_plane(d.uc, d.vc, fx, fy, cx, cy, rot, trans, sc.CUBE_SIZE)
            gx, gy = sc.GROUND_TRUTH[cls]
            assert math.hypot(p[0] - gx, p[1] - gy) < 0.1


def test_edge_ring_does_not_create_a_phantom_yellow_cube():
    """Regresion: el borde suavizado de un cubo verde no debe producir un 'amarillo' fantasma."""
    rng = np.random.default_rng(1)
    cam = camera_model()
    det = vz.CubeDetector(vz.AIColorClassifier())
    cubes = dict(sc.GROUND_TRUTH)
    del cubes['yellow']
    img = render_scene(rng, cam, cubes, 1.0, (1, 1, 1), 0)
    assert 'yellow' not in vz.best_per_class(det.detect(img))
