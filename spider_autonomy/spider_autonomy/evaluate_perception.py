"""Evaluacion offline de la percepcion: metodo clasico (HSV) vs IA (MLP).

Genera escenas cenitales sinteticas con la MISMA geometria de la camara del mundo
(intrinsecos + TF), variando iluminacion, tinte de luz y ruido, y mide para cada metodo:
exactitud de clasificacion, tasa de deteccion, falsos positivos, error de pose, tiempo de
inferencia y casos de falla. No requiere ROS ni Gazebo:

    ros2 run spider_autonomy evaluate_perception --frames 40
    ros2 run spider_autonomy evaluate_perception --gazebo-samples ~/spider_results/gazebo_samples.npz

Los albedos de evaluacion son los del SDF (distintos de los de entrenamiento), de modo que la
prueba no es una simple repeticion del conjunto de entrenamiento. La validacion final se hace
con muestras reales de Gazebo (``--gazebo-samples``, generadas con ``capture_dataset:=true``).
"""
import argparse
import json
import math
import os

import cv2
import numpy as np

from spider_autonomy import scenario as sc
from spider_autonomy import vision as vz

# Colores de los materiales del SDF (RGB 0-255)
EVAL_ALBEDO = {
    'red': (230, 26, 26),
    'green': (26, 217, 26),
    'blue': (26, 51, 242),
    'yellow': (242, 217, 26),
}
# (nombre, factor de luz, tinte RGB, sigma de ruido)
CONDITIONS = [
    ('nominal', 1.00, (1.00, 1.00, 1.00), 4),
    ('luz_baja_0.6', 0.60, (1.00, 1.00, 1.00), 4),
    ('luz_muy_baja_0.35', 0.35, (1.00, 1.00, 1.00), 4),
    ('luz_alta_1.3', 1.30, (1.00, 1.00, 1.00), 4),
    ('luz_calida', 1.00, (1.15, 1.00, 0.80), 4),
    ('luz_fria', 1.00, (0.80, 1.00, 1.15), 4),
    ('ruido_alto', 1.00, (1.00, 1.00, 1.00), 22),
    ('penumbra_calida', 0.50, (1.15, 1.00, 0.80), 8),
]
MATCH_RADIUS = 0.35   # m: una deteccion "corresponde" a un cubo si cae a menos de esto


def camera_model():
    fx, fy, cx, cy = sc.default_intrinsics()
    rot = vz.rpy_to_matrix(*sc.CAM_RPY)
    trans = np.array([sc.CAM_X, sc.CAM_Y, sc.CAM_Z])
    return fx, fy, cx, cy, rot, trans


def _poly(img, pts_world, color_bgr, cam):
    fx, fy, cx, cy, rot, trans = cam
    px = [vz.project_world(p, fx, fy, cx, cy, rot, trans) for p in pts_world]
    if any(p is None for p in px):
        return
    cv2.fillPoly(img, [np.round(np.array(px)).astype(np.int32)], color_bgr)


def _rect_corners(cx, cy, sx, sy, yaw, z):
    c, s = math.cos(yaw), math.sin(yaw)
    return [(cx + c * dx - s * dy, cy + s * dx + c * dy, z)
            for dx, dy in ((-sx / 2, -sy / 2), (sx / 2, -sy / 2), (sx / 2, sy / 2), (-sx / 2, sy / 2))]


def render_scene(rng, cam, cubes, light, cast, sigma):
    """Imagen BGR 320x240 de la mesa vista desde arriba."""
    img = np.full((sc.IMG_H, sc.IMG_W, 3), 25, np.uint8)

    def col(rgb):   # RGB 0-255 -> BGR con luz y tinte
        v = np.clip(np.array(rgb, float) * light * np.array(cast), 0, 255)
        return tuple(int(c) for c in v[::-1])

    t = sc.TABLE
    _poly(img, _rect_corners(t[0], t[1], t[2], t[3], 0.0, 0.0), col((140, 97, 56)), cam)
    for ob in sc.OBSTACLES:                                  # muro y caja (gris), cara superior
        _poly(img, _rect_corners(*ob, 0.6), col((77, 77, 77)), cam)
    fx, fy, cx, cy, rot, trans = cam
    pc = vz.project_world((0, 0, 0.01), fx, fy, cx, cy, rot, trans)
    if pc:                                                   # marca blanca de la base
        cv2.circle(img, (int(pc[0]), int(pc[1])), int(0.45 * fx / sc.CAM_Z), col((230, 230, 230)), -1)

    # La arana en una pose aleatoria: panza gris-cafe, cuerpo gris, patas negras, ojos rojos
    sx, sy = rng.uniform(0.3, 3.2), rng.uniform(-2.0, 2.0)
    yaw = rng.uniform(-math.pi, math.pi)
    c, s = math.cos(yaw), math.sin(yaw)

    def body(dx, w, h, z, rgb):
        _poly(img, _rect_corners(sx + c * dx, sy + s * dx, w, h, yaw, z), col(rgb), cam)

    for k in range(8):                                       # patas (finas, negras)
        a = yaw + (1 if k % 2 else -1) * (0.6 + 0.3 * (k // 2))
        _poly(img, _rect_corners(sx + 0.35 * math.cos(a), sy + 0.35 * math.sin(a), 0.7, 0.05, a, 0.3),
              col((5, 5, 5)), cam)
    body(-0.55, 0.5, 0.45, 0.4, (56, 43, 43))
    body(0.0, 0.6, 0.4, 0.2, (51, 51, 51))
    body(0.425, 0.25, 0.25, 0.3, (51, 51, 51))
    for ey in (-0.06, 0.06):                                 # ojos rojos (minusculos)
        _poly(img, _rect_corners(sx + c * 0.55 - s * ey, sy + s * 0.55 + c * ey, 0.04, 0.04, yaw, 0.3),
              col((255, 0, 0)), cam)

    for name, (x, y) in cubes.items():
        _poly(img, _rect_corners(x, y, sc.CUBE_SIZE, sc.CUBE_SIZE, 0.0, sc.CUBE_SIZE),
              col(EVAL_ALBEDO[name]), cam)
    img = cv2.GaussianBlur(img, (3, 3), 0.6)
    if sigma > 0:
        img = np.clip(img.astype(float) + rng.normal(0, sigma, img.shape), 0, 255).astype(np.uint8)
    return img


def evaluate_synthetic(frames, seed, quiet=False):
    rng = np.random.default_rng(seed)
    cam = camera_model()
    fx, fy, cx, cy, rot, trans = cam
    ai = vz.AIColorClassifier()
    det = vz.CubeDetector(ai)
    total = vz.ComparisonStats()
    rows = []
    for name, light, cast, sigma in CONDITIONS:
        st = vz.ComparisonStats()
        found = {'classic': 0, 'ai': 0, 'pipeline': 0}
        fp = 0
        for _ in range(frames):
            cubes = {k: (x + rng.uniform(-0.25, 0.25), y + rng.uniform(-0.25, 0.25))
                     for k, (x, y) in sc.GROUND_TRUTH.items()}
            img = render_scene(rng, cam, cubes, light, cast, sigma)
            dets = det.detect(img)
            hit = {'classic': set(), 'ai': set(), 'pipeline': set()}
            for d in dets:
                p = vz.backproject_to_plane(d.uc, d.vc, fx, fy, cx, cy, rot, trans, sc.CUBE_SIZE)
                if p is None:
                    continue
                truth, dmin = None, 1e9
                for k, (x, y) in cubes.items():
                    e = math.hypot(p[0] - x, p[1] - y)
                    if e < dmin:
                        truth, dmin = k, e
                if dmin > MATCH_RADIUS:
                    fp += 1
                    if len(st.failures) < st.MAX_FAILURES:
                        st.failures.append({'ctx': name, 'truth': 'ninguno (falso positivo)',
                                            'classic': d.classic, 'ai': d.ai,
                                            'ai_prob': round(d.ai_prob, 3), 'area': d.area,
                                            'xy': [round(float(p[0]), 2), round(float(p[1]), 2)]})
                    continue
                st.add_detection(d, truth, dmin, context=name)
                for m, lab in (('classic', d.classic), ('ai', d.ai), ('pipeline', d.label)):
                    if lab == truth:
                        hit[m].add(truth)
            st.add_frame(hit['pipeline'])
            for m in found:
                found[m] += len(hit[m])
        n_cubes = frames * len(sc.CLASSES)
        r = st.report()
        rows.append({
            'condicion': name, 'luz': light, 'tinte': cast, 'ruido_sigma': sigma,
            'exactitud_clasico': r['exactitud_clasico'], 'exactitud_ia': r['exactitud_ia'],
            'deteccion_clasico': found['classic'] / n_cubes, 'deteccion_ia': found['ai'] / n_cubes,
            'deteccion_pipeline': found['pipeline'] / n_cubes, 'falsos_positivos': fp,
            'error_pose_media_m': r['error_pose_m']['media'],
        })
        # acumulado global
        total.n += st.n
        for m in total.ok:
            total.ok[m] += st.ok[m]
        for m in ('classic', 'ai'):
            total.times[m] += st.times[m]
            for t_, row in st.confusion[m].items():
                dst = total.confusion[m].setdefault(t_, {})
                for p_, v in row.items():
                    dst[p_] = dst.get(p_, 0) + v
        total.fallbacks += st.fallbacks
        total.failures += st.failures[:6]
        for k in sc.CLASSES:
            total.pos_err[k] += st.pos_err[k]
    rep = total.report()
    rep['failures_sample'] = total.failures[:15]
    rep['casos_de_falla'] = rep['casos_de_falla'][:15]
    rep['por_condicion'] = rows
    rep['entrenamiento'] = {'muestras_sinteticas': ai.n_synthetic, 'tiempo_s': ai.train_time_s,
                            'exactitud_entrenamiento': ai.train_accuracy}
    return rep


def evaluate_gazebo_samples(path):
    """Evalua ambos metodos con muestras capturadas en Gazebo (X: RGB medio, hue, y: etiqueta)."""
    d = np.load(path, allow_pickle=True)
    X, hue, y = d['X'], d['hue'], d['y']
    ai = vz.AIColorClassifier()
    ok_c = ok_a = 0
    fails = []
    for feat, h, lab in zip(X, hue, y):
        truth = vz.CLASSES[int(lab)]
        c = vz.hue_to_label(float(h))
        a, p = ai.predict_features(feat)
        ok_c += int(c == truth)
        ok_a += int(a == truth)
        if (c != truth or a != truth) and len(fails) < 15:
            fails.append({'truth': truth, 'classic': c, 'ai': a, 'ai_prob': round(p, 3)})
    n = max(len(X), 1)
    return {'muestras_gazebo': int(len(X)), 'exactitud_clasico': ok_c / n,
            'exactitud_ia': ok_a / n, 'casos_de_falla': fails}


def print_report(rep):
    print('\n=== COMPARACION CLASICO (HSV) vs IA (MLP) — escenas sinteticas ===')
    print(f"{'condicion':<20}{'exact.clas':>11}{'exact.IA':>10}{'det.clas':>10}{'det.IA':>9}"
          f"{'FP':>5}{'err pose [m]':>14}")
    for r in rep['por_condicion']:
        e = r['error_pose_media_m']
        print(f"{r['condicion']:<20}{r['exactitud_clasico']:>11.3f}{r['exactitud_ia']:>10.3f}"
              f"{r['deteccion_clasico']:>10.3f}{r['deteccion_ia']:>9.3f}{r['falsos_positivos']:>5}"
              f"{(e if e is not None else float('nan')):>14.3f}")
    print(f"\nGLOBAL  exactitud clasico={rep['exactitud_clasico']:.3f}  IA={rep['exactitud_ia']:.3f}  "
          f"IA con respaldo={rep['exactitud_pipeline_ia_con_respaldo']:.3f}  "
          f"(la IA cedio al clasico {rep['ia_cedio_al_clasico']} veces)")
    for k in ('tiempo_clasico_ms', 'tiempo_ia_ms'):
        t = rep[k]
        print(f"{k:<20} media={t['mean']:.4f} ms  std={t['std']:.4f}  p95={t['p95']:.4f}")
    print(f"error de pose: media={rep['error_pose_m']['media']:.3f} m  max={rep['error_pose_m']['max']:.3f} m")
    print(f"entrenamiento IA: {rep['entrenamiento']}")
    print('matriz de confusion (fila=real):')
    for m in ('classic', 'ai'):
        print(f'  {m}: {rep["matriz_confusion"][m]}')
    print('primeros casos de falla:')
    for f in rep['casos_de_falla'][:8]:
        print('  ', f)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--frames', type=int, default=40, help='cuadros por condicion')
    ap.add_argument('--seed', type=int, default=1)
    ap.add_argument('--out', default=os.path.expanduser('~/spider_results'))
    ap.add_argument('--gazebo-samples', default=None, help='npz capturado con capture_dataset:=true')
    args = ap.parse_args(argv)
    os.makedirs(args.out, exist_ok=True)

    rep = evaluate_synthetic(args.frames, args.seed)
    print_report(rep)
    if args.gazebo_samples:
        g = evaluate_gazebo_samples(os.path.expanduser(args.gazebo_samples))
        rep['gazebo'] = g
        print(f"\n=== MUESTRAS REALES DE GAZEBO ({g['muestras_gazebo']}) ===\n"
              f"exactitud clasico={g['exactitud_clasico']:.3f}  IA={g['exactitud_ia']:.3f}")
    path = os.path.join(args.out, 'perception_eval.json')
    with open(path, 'w') as fh:
        json.dump(rep, fh, indent=2, default=lambda o: o.tolist() if hasattr(o, 'tolist') else str(o))
    print(f'\nResultados guardados en {path}')


if __name__ == '__main__':
    main()
