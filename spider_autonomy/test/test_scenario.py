"""Verifica que scenario.py coincide con el mundo SDF (fuente de los duplicados)."""
import os
import xml.etree.ElementTree as ET

import pytest

from spider_autonomy import scenario as sc


def _find_sdf():
    here = os.path.dirname(os.path.abspath(__file__))
    cand = os.path.join(here, '..', '..', 'spider_description', 'worlds', 'spider_world.sdf')
    if os.path.exists(cand):
        return cand
    try:
        from ament_index_python.packages import get_package_share_directory
        cand = os.path.join(get_package_share_directory('spider_description'), 'worlds', 'spider_world.sdf')
        return cand if os.path.exists(cand) else None
    except Exception:  # noqa
        return None


@pytest.fixture(scope='module')
def world():
    path = _find_sdf()
    if path is None:
        pytest.skip('spider_world.sdf no encontrado')
    return ET.parse(path).getroot().find('world')


def _model(world, name):
    for m in world.findall('model'):
        if m.get('name') == name:
            return m
    raise AssertionError(f'modelo {name} no esta en el SDF')


def _pose(model):
    return [float(v) for v in model.find('pose').text.split()]


def _box_size(model):
    return [float(v) for v in model.find('.//visual/geometry/box/size').text.split()]


def test_cubes_match_ground_truth(world):
    for cls, (gx, gy) in sc.GROUND_TRUTH.items():
        p = _pose(_model(world, f'cube_{cls}'))
        assert (p[0], p[1]) == pytest.approx((gx, gy))
        assert _box_size(_model(world, f'cube_{cls}'))[0] == pytest.approx(sc.CUBE_SIZE)


def test_obstacles_match(world):
    for name, (cx, cy, sx, sy, yaw) in zip(('obstacle_wall', 'obstacle_box'), sc.OBSTACLES):
        m = _model(world, name)
        p, s = _pose(m), _box_size(m)
        assert (p[0], p[1], p[5]) == pytest.approx((cx, cy, yaw))
        assert (s[0], s[1]) == pytest.approx((sx, sy))


def test_camera_and_table_match(world):
    p = _pose(_model(world, 'overhead_camera_model'))
    assert tuple(p[:3]) == pytest.approx((sc.CAM_X, sc.CAM_Y, sc.CAM_Z))
    cam = world.find('.//sensor/camera')
    assert int(cam.find('image/width').text) == sc.IMG_W
    assert int(cam.find('image/height').text) == sc.IMG_H
    assert float(cam.find('horizontal_fov').text) == pytest.approx(sc.HFOV)
    t = _model(world, 'work_table')
    tp, ts = _pose(t), [float(v) for v in t.find('.//visual/geometry/box/size').text.split()]
    assert (tp[0], tp[1], ts[0], ts[1]) == pytest.approx(sc.TABLE)


def test_bridge_has_camera_topics():
    here = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(here, '..', '..', 'spider_description', 'config', 'bridge.yaml')
    if not os.path.exists(path):
        pytest.skip('bridge.yaml no encontrado')
    text = open(path).read()
    for topic in ('/overhead_camera/image_raw', '/overhead_camera/camera_info', '/cmd_vel', '/odom', '/tf'):
        assert f'"{topic}"' in text
