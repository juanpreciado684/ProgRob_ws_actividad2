"""Planificador A* sobre rejilla de ocupación (sin dependencias de ROS)."""
import heapq
import math


def dist_to_rect(px, py, rect):
    """Distancia de un punto a un rectángulo orientado (cx, cy, sx, sy, yaw)."""
    cx, cy, sx, sy, yaw = rect[:5]
    dx, dy = px - cx, py - cy
    c, s = math.cos(-yaw), math.sin(-yaw)
    lx, ly = c * dx - s * dy, s * dx + c * dy
    qx = max(abs(lx) - sx / 2.0, 0.0)
    qy = max(abs(ly) - sy / 2.0, 0.0)
    return math.hypot(qx, qy)


# Huella de la arana respecto al centro de odometria (x adelante): cola -0.8 m, cabeza +0.55 m,
# semiancho 0.25 m. Se usa para medir la holgura real a los obstaculos durante la corrida.
FOOTPRINT = [(-0.8 + 0.1 * i, fy) for i in range(14) for fy in (-0.25, 0.0, 0.25)]


def footprint_clearance(x, y, yaw, rects):
    """Distancia minima entre la huella de la arana (pose x, y, yaw) y los rectangulos."""
    c, s = math.cos(yaw), math.sin(yaw)
    best = float('inf')
    for fx, fy in FOOTPRINT:
        px, py = x + fx * c - fy * s, y + fx * s + fy * c
        for r in rects:
            best = min(best, dist_to_rect(px, py, r))
    return best


def path_length(path):
    """Longitud total (m) de una lista de waypoints."""
    return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(path, path[1:]))


class GridPlanner:
    # Huella real de la arana respecto al centro de odometria (x adelante):
    # cabeza +0.55, espinerete -1.05; semiancho 0.25
    FOOT_X = (-0.8, 0.55)
    FOOT_Y = 0.25
    # Si el inicio cae dentro de la zona inflada (p. ej. tras una recuperacion), se permite
    # atravesar celdas inflada-pero-no-ocupadas hasta ESCAPE_RADIUS del inicio para poder salir.
    ESCAPE_RADIUS = 1.3
    HARD_CLEARANCE = 0.3      # nunca a menos de esto de un obstaculo real

    def __init__(self, obstacles, bounds, inflation=0.95, res=0.1, margin=0.12, use_footprint=False):
        self.margin = margin
        self.use_footprint = use_footprint
        self._cache = {}
        self.obstacles = obstacles
        self.xmin, self.xmax, self.ymin, self.ymax = bounds
        self.inflation = inflation
        self.res = res
        self.nx = int(round((self.xmax - self.xmin) / res)) + 1
        self.ny = int(round((self.ymax - self.ymin) / res)) + 1

    def to_cell(self, x, y):
        i = int(round((x - self.xmin) / self.res))
        j = int(round((y - self.ymin) / self.res))
        return min(max(i, 0), self.nx - 1), min(max(j, 0), self.ny - 1)

    def to_xy(self, i, j):
        return self.xmin + i * self.res, self.ymin + j * self.res

    def is_free(self, x, y, heading=None):
        if not (self.xmin <= x <= self.xmax and self.ymin <= y <= self.ymax):
            return False
        if heading is None:
            # r = (cx, cy, sx, sy, yaw[, inflacion propia]); los cubos usan una inflacion menor
            return all(dist_to_rect(x, y, r) > (r[5] if len(r) > 5 else self.inflation)
                       for r in self.obstacles)
        # huella rectangular orientada segun el rumbo de avance
        key = (round(x, 2), round(y, 2), round(heading, 2))
        if key in self._cache:
            return self._cache[key]
        c, s = math.cos(heading), math.sin(heading)
        ok = True
        n = int((self.FOOT_X[1] - self.FOOT_X[0]) / 0.15) + 1
        for i in range(n + 1):
            fx = self.FOOT_X[0] + (self.FOOT_X[1] - self.FOOT_X[0]) * i / n
            for fy in (-self.FOOT_Y, 0.0, self.FOOT_Y):
                px, py = x + fx * c - fy * s, y + fx * s + fy * c
                if any(dist_to_rect(px, py, r) <= self.margin for r in self.obstacles):
                    ok = False
                    break
            if not ok:
                break
        self._cache[key] = ok
        return ok

    def occupancy_data(self):
        """Mapa de ocupacion (con inflacion) en orden de fila para nav_msgs/OccupancyGrid:
        100 = ocupada/inflada, 0 = libre."""
        return [0 if self.is_free(*self.to_xy(i, j)) else 100
                for j in range(self.ny) for i in range(self.nx)]

    def line_free(self, a, b):
        n = max(int(math.hypot(b[0] - a[0], b[1] - a[1]) / 0.05), 1)
        hd = math.atan2(b[1] - a[1], b[0] - a[0]) if self.use_footprint else None
        return all(
            self.is_free(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n, hd)
            for k in range(1, n + 1))

    def plan(self, start, goal, goal_radius):
        """A* desde start hasta cualquier celda a <= goal_radius de goal."""
        si, sj = self.to_cell(*start)
        escape = not self.is_free(start[0], start[1])   # el inicio esta dentro de la zona inflada
        moves = [(1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0),
                 (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414)]
        openq = [(0.0, 0.0, (si, sj))]
        came = {(si, sj): None}
        g = {(si, sj): 0.0}
        found = None
        while openq:
            _, gc, cur = heapq.heappop(openq)
            cx, cy = self.to_xy(*cur)
            if math.hypot(cx - goal[0], cy - goal[1]) <= goal_radius:
                found = cur
                break
            if gc > g.get(cur, 1e9):
                continue
            for di, dj, cost in moves:
                nb = (cur[0] + di, cur[1] + dj)
                if not (0 <= nb[0] < self.nx and 0 <= nb[1] < self.ny):
                    continue
                nx_, ny_ = self.to_xy(*nb)
                free = self.is_free(nx_, ny_, math.atan2(dj, di) if self.use_footprint else None)
                if not free and escape and self.xmin <= nx_ <= self.xmax and self.ymin <= ny_ <= self.ymax:
                    free = (math.hypot(nx_ - start[0], ny_ - start[1]) <= self.ESCAPE_RADIUS and
                            all(dist_to_rect(nx_, ny_, r) > self.HARD_CLEARANCE for r in self.obstacles))
                if not free:
                    continue
                ng = gc + cost * self.res
                if ng < g.get(nb, 1e9):
                    g[nb] = ng
                    came[nb] = cur
                    h = math.hypot(nx_ - goal[0], ny_ - goal[1])
                    heapq.heappush(openq, (ng + h, ng, nb))
        if found is None:
            return None
        path = []
        c = found
        while c is not None:
            path.append(self.to_xy(*c))
            c = came[c]
        path.reverse()
        path[0] = (start[0], start[1])
        return self.smooth(path)

    def smooth(self, path):
        """Atajos por línea de vista para tener pocos waypoints."""
        out = [path[0]]
        i = 0
        while i < len(path) - 1:
            j = len(path) - 1
            while j > i + 1 and not self.line_free(path[i], path[j]):
                j -= 1
            out.append(path[j])
            i = j
        return out
