"""Pruebas del planificador A* (sin ROS)."""
import math

from spider_autonomy import scenario as sc
from spider_autonomy.planner import GridPlanner, dist_to_rect, footprint_clearance, path_length


def _planner(extra=()):
    return GridPlanner(list(sc.OBSTACLES) + list(extra), sc.MAP_BOUNDS, inflation=0.95)


def test_path_reaches_every_cube_and_avoids_obstacles():
    pl = _planner()
    for cls, (gx, gy) in sc.GROUND_TRUTH.items():
        path = pl.plan(sc.BASE, (gx, gy), 0.77)
        assert path is not None, f'sin ruta a {cls}'
        assert math.hypot(path[-1][0] - gx, path[-1][1] - gy) <= 0.77 + 1e-6
        # todos los puntos intermedios respetan la inflacion
        n = 60
        for a, b in zip(path, path[1:]):
            for k in range(n + 1):
                x, y = a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n
                assert all(dist_to_rect(x, y, r) > 0.95 - 0.06 for r in sc.OBSTACLES)


def test_goal_inside_obstacle_has_no_path():
    assert _planner().plan(sc.BASE, (1.8, 0.0), 0.5) is None


def test_return_to_base_exists_from_every_cube():
    pl = _planner()
    for gx, gy in sc.GROUND_TRUTH.values():
        d = math.hypot(gx, gy)                       # punto a 1.15 m del cubo, hacia la base
        start = (gx - gx / d * 1.15, gy - gy / d * 1.15)
        assert pl.plan(start, sc.BASE, 0.2) is not None


def test_can_escape_when_starting_inside_the_inflated_zone():
    pl = _planner()
    start = (4.0, 0.7)                               # a ~0.5 m de la caja: dentro de la inflacion
    assert not pl.is_free(*start)
    path = pl.plan(start, sc.BASE, 0.2)
    assert path is not None
    assert all(dist_to_rect(x, y, r) > 0.3 for x, y in path for r in sc.OBSTACLES)


def test_start_next_to_real_obstacle_cannot_escape():
    pl = _planner()
    assert pl.plan((2.1, 0.0), sc.BASE, 0.2) is None   # pegado al muro: no se atraviesa


def test_occupancy_grid_matches_dimensions_and_marks_obstacles():
    pl = _planner()
    data = pl.occupancy_data()
    assert len(data) == pl.nx * pl.ny
    i, j = pl.to_cell(1.8, 0.0)                    # centro del muro
    assert data[j * pl.nx + i] == 100
    i, j = pl.to_cell(0.0, 0.0)                    # base libre
    assert data[j * pl.nx + i] == 0


def test_footprint_clearance_and_path_length():
    assert footprint_clearance(0.0, 0.0, 0.0, sc.OBSTACLES) > 1.0
    assert footprint_clearance(1.8, 0.0, 0.0, sc.OBSTACLES) == 0.0   # encima del muro
    assert abs(path_length([(0, 0), (3, 4)]) - 5.0) < 1e-9
