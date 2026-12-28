"""Todos los elementos de las pistas. Cada función devuelve una malla en coordenadas del juego."""
import math
import random

from mathutils import Matrix, Vector, noise

from lib import *  # noqa: F401,F403

V = Vector


def _cone_tier(g, y, r, h, col, seed, snow=True):
    """Falda de ramas: borde en estrella caído, con nieve encima."""
    rnd = random.Random(seed)
    n = 14
    verts, cols, faces = [], [], []
    for i in range(n):
        a = i / n * math.tau + seed
        k = 1.0 if i % 2 == 0 else 0.68
        k *= rnd.uniform(0.88, 1.12)
        verts.append(V((math.cos(a) * r * k, y - (0.22 if i % 2 == 0 else 0.0) * r, math.sin(a) * r * k)))
        cols.append(mix(col, SNOW, 0.75 if (snow and i % 2 == 0) else 0.0))
    for i in range(n):
        a = i / n * math.tau + seed
        k = 0.55 * (1.0 if i % 2 == 0 else 0.86)
        verts.append(V((math.cos(a) * r * k, y + h * 0.42, math.sin(a) * r * k)))
        cols.append(mix(col, SNOW, 0.92 if snow else 0.1))
    verts.append(V((0, y + h, 0)))
    cols.append(SNOW if snow else col)
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, n + i, n + j, j))
        faces.append((n + i, 2 * n, n + j))
    under = len(verts)
    verts.append(V((0, y + h * 0.2, 0)))
    cols.append(mix(col, DARK, 0.5))
    for i in range(n):
        faces.append((i, (i + 1) % n, under))
    g.add(verts, faces, cols)


def pine(seed=0, h=9.0, snow=True):
    g = Geo()
    g.tube([(0, -0.4, 0), (0, h * 0.5, 0)], [h * 0.055, h * 0.035], BARK_D, seg=8)
    tiers = 5
    for i in range(tiers):
        t = i / (tiers - 1)
        col = mix(PINE_D, PINE_L, t * 0.8)
        _cone_tier(g, h * (0.17 + t * 0.55), h * (0.30 - t * 0.19), h * (0.26 - t * 0.04), col, seed * 7 + i, snow)
    g.ball((0, -0.1, 0), h * 0.16, SNOW_SH, sc=(1, 0.3, 1), rough=0.3, seed=seed)
    return g


def araucaria(seed=0, h=13.0):
    g = Geo()
    rnd = random.Random(seed + 40)
    g.tube([(0, -0.4, 0), (0.1, h * 0.55, 0), (0, h * 0.96, 0)], [h * 0.045, h * 0.03, h * 0.014], BARK, seg=10)
    for i in range(int(h * 1.6)):  # escamas del tronco
        y = 0.4 + i * h * 0.93 / (h * 1.6)
        a = i * 2.4
        r = h * 0.042 * (1 - y / h * 0.6)
        g.ball((math.cos(a) * r, y, math.sin(a) * r), h * 0.014, BARK_D, sc=(1, 0.6, 1), sub=1)
    levels = 4
    for l in range(levels):
        t = l / (levels - 1)
        y = h * (0.62 + t * 0.34)
        reach = h * (0.30 - t * 0.17)
        n = 7
        for k in range(n):
            a = k / n * math.tau + l * 0.6 + rnd.uniform(-0.15, 0.15)
            d = V((math.cos(a), 0, math.sin(a)))
            p0 = V((0, y, 0))
            p1 = p0 + d * reach * 0.6 + V((0, -reach * 0.16, 0))
            p2 = p0 + d * reach + V((0, reach * 0.14, 0))
            g.tube([p0, p1, p2], [h * 0.012, h * 0.010, h * 0.008], BARK_D, seg=5, cap=False)
            for q, s in ((p1.lerp(p2, 0.35), 0.75), (p2, 1.0)):
                g.ball(q, h * 0.045 * s, PINE, sc=(1, 0.8, 1), rough=0.55, seed=k + l * 9, snow=0.45)
    g.ball((0, h * 0.99, 0), h * 0.055, PINE, rough=0.5, seed=seed, snow=0.3)
    g.ball((0, -0.1, 0), h * 0.13, SNOW_SH, sc=(1, 0.3, 1), rough=0.3, seed=seed)
    return g


def dead_tree(seed=0, h=8.0):
    g = Geo()
    rnd = random.Random(seed + 3)

    def branch(p, d, ln, r, depth):
        mid = p + d * ln * 0.5 + V((rnd.uniform(-.2, .2), 0.1, rnd.uniform(-.2, .2))) * ln * 0.3
        end = p + d * ln
        g.tube([p, mid, end], [r, r * 0.75, r * 0.45], BARK_D, seg=6, cap=depth == 0)
        if depth > 0:
            for _ in range(2 if depth > 1 else 3):
                nd = (d + V((rnd.uniform(-1, 1), rnd.uniform(0, 0.9), rnd.uniform(-1, 1))) * 0.8).normalized()
                branch(mid.lerp(end, rnd.random()), nd, ln * 0.65, r * 0.5, depth - 1)

    branch(V((0, -0.3, 0)), V((0, 1, 0)), h * 0.55, h * 0.055, 2)
    g.ball((0, -0.1, 0), h * 0.12, SNOW_SH, sc=(1, 0.35, 1), rough=0.3, seed=seed)
    return g


def rock(seed=0, r=2.0, col=ROCK):
    g = Geo()
    g.ball((0, r * 0.35, 0), r, col, sc=(1.1, 0.75, 1), rough=0.45, sub=3, seed=seed, snow=0.55)
    g.ball((r * 0.9, r * 0.1, r * 0.3), r * 0.45, mix(col, ROCK_D, .4), rough=0.4, seed=seed + 1, snow=0.6)
    return g


def cliff(seed=0):
    """Pared de cañón de 16 m de largo."""
    g = Geo()
    for i in range(6):
        z = -7 + i * 2.8
        h = 7 + 3 * noise.noise(V((i * 0.9 + seed, 0, 0)))
        g.ball((0, h * 0.4, z), 1, ROCK_W, sc=(2.4, h * 0.62, 2.4), rough=0.3, sub=3, seed=seed + i, snow=0.72)
        g.ball((-1.2, h * 0.15, z + 1.2), 1, mix(ROCK_W, ROCK_D, .5), sc=(1.7, h * 0.3, 1.5), rough=0.35,
               seed=i * 3, snow=0.7)
    return g


def spire(seed=0, h=14.0):
    g = Geo()
    g.ball((0, h * 0.36, 0), 1, ROCK_D, sc=(h * 0.16, h * 0.5, h * 0.16), rough=0.4, sub=3, seed=seed, snow=0.7)
    g.ball((h * 0.12, h * 0.16, h * 0.04), 1, ROCK, sc=(h * 0.1, h * 0.26, h * 0.1), rough=0.35, seed=seed + 2,
           snow=0.6)
    g.ball((0, h * 0.82, 0), h * 0.07, SNOW, sc=(1, 1.3, 1), rough=0.3, seed=seed)
    return g


def bush(seed=0):
    """Mata de helecho escarchado."""
    g = Geo()
    rnd = random.Random(seed)
    for k in range(9):
        a = k / 9 * math.tau + rnd.uniform(-.2, .2)
        d = V((math.cos(a), 0, math.sin(a)))
        s = V((-d.z, 0, d.x))
        ln = rnd.uniform(1.0, 1.5)
        prev_l = prev_r = V((0, 0.05, 0))
        for i in range(1, 6):
            t = i / 5
            c = d * ln * t + V((0, math.sin(t * 2.4) * ln * 0.62, 0))
            w = 0.26 * (1 - t) * (1.0 if i % 2 else 0.6) + 0.02
            l, r = c + s * w, c - s * w
            g.poly([prev_l, l, r, prev_r], mix(PINE, SNOW, t * t * 0.8))
            prev_l, prev_r = l, r
    g.ball((0, 0.05, 0), 0.55, SNOW, sc=(1, 0.4, 1), rough=0.3, seed=seed)
    return g


def drift(seed=0):
    g = Geo()
    g.ball((0, -0.25, 0), 1, SNOW, sc=(3.2, 0.9, 2.4), rough=0.25, sub=3, seed=seed)
    g.ball((2.0, -0.3, 0.8), 1, SNOW_SH.lerp(SNOW, .5), sc=(1.8, 0.7, 1.5), rough=0.25, seed=seed + 1)
    return g


def rib():
    """Arco de costilla gigante que cruza la pista (31 m)."""
    g = Geo()
    for x in (-1, 1):
        pts = [V((x * 15.6 * math.cos(a), 12.5 * math.sin(a), 0)) for a in [i * 0.15 for i in range(0, 11)]]
        radii = [1.15 - i * 0.075 for i in range(len(pts))]
        g.tube(pts, radii, BONE, seg=10)
        g.ball(pts[0] + V((0, .2, 0)), 1.5, BONE_D, sc=(1, 0.7, 1), rough=0.25, seed=x)
        for i in (3, 6):
            g.ball(pts[i] + V((0, radii[i] * .8, 0)), radii[i] * .9, SNOW, sc=(1.1, 0.5, 1.1), rough=0.3, seed=i)
    for i in range(-2, 3):  # vértebras
        g.ball((i * 1.5, 12.45 - abs(i) * 0.1, 0), 0.85, BONE, sc=(0.8, 0.9, 1.1), rough=0.12, seed=i)
        g.tube([(i * 1.5, 12.8, 0), (i * 1.7, 14.2 - abs(i) * .3, -0.3)], [0.32, 0.08], BONE_D, seg=6)
    return g


def skull():
    g = Geo()
    g.ball((0, 2.4, 0), 2.6, BONE, sc=(1, 0.92, 1.05), rough=0.08, sub=3)
    g.box((0, 1.5, -3.0), (2.6, 1.7, 3.0), BONE, bevel=0.6)
    for x in (-1, 1):
        g.ball((x * 1.35, 2.75, -2.05), 0.72, DARK, sc=(1, 1.1, 0.6))
        g.ball((x * 0.45, 1.85, -4.5), 0.2, DARK)
        g.tube([(x * 1.7, 3.8, 0.2), (x * 3.0, 5.0, 0.8), (x * 3.2, 6.2, 0.2)], [0.6, 0.38, 0.06], BONE_D, seg=8)
    for i in range(6):
        x = -1.05 + i * 0.42
        g.tube([(x, 0.75, -4.3), (x, 0.0, -4.35)], [0.19, 0.02], BONE, seg=5)
    g.ball((0, 4.6, 0.3), 1.6, SNOW, sc=(1.2, 0.35, 1.2), rough=0.3)
    return g


def totem(k=0):
    g = Geo()
    cols = [rgb(0xE8833A), rgb(0xF2C335), rgb(0x4FB06A), rgb(0x57A8CF)]
    g.box((0, 0.5, 0), (3.2, 1.2, 3.2), ROCK, bevel=0.35)
    y = 1.1
    for j in range(3):
        c = cols[(k + j) % 4]
        g.tube([(0, y, 0), (0, y + 2.0, 0)], 1.15, c, seg=12)
        g.tube([(0, y, 0), (0, y + 0.22, 0)], 1.32, WOOD_D, seg=12)
        for x in (-1, 1):
            g.ball((x * 0.46, y + 1.3, -1.06), 0.27, SNOW, sc=(1, 1, 0.5))
            g.ball((x * 0.46, y + 1.3, -1.2), 0.13, DARK)
            g.box((x * 0.48, y + 1.68, -1.12), (0.75, 0.18, 0.3), WOOD_D, rot=rot(z=x * 0.22), bevel=0.05)
        g.tube([(0, y + 0.95, -1.0), (0, y + 0.62, -1.75)], [0.34, 0.03], AMBER, seg=8)
        y += 2.05
    for x in (-1, 1):
        g.poly([(x * 1.0, y - 2.6, 0), (x * 3.4, y - 1.1, .1), (x * 3.0, y - 2.1, .05), (x * 1.0, y - 3.5, 0)],
               cols[(k + 3) % 4])
    for j in range(-2, 3):
        g.tube([(j * 0.4, y, 0), (j * 0.95, y + 1.9 - abs(j) * .25, 0.15)], [0.3, 0.05], cols[(j + k) % 4], seg=6)
    g.ball((0, y + 0.1, 0), 1.1, SNOW, sc=(1.1, 0.35, 1.1), rough=0.3)
    return g


def hut():
    g = Geo()
    n = 12
    verts, faces, cols = [], [], []
    for i in range(n):
        a = i / n * math.tau
        verts.append(V((math.cos(a) * 4.2, -0.3, math.sin(a) * 4.2)))
        cols.append(mix(LEATHER, DARK, 0.25 * (i % 2)))
    for i in range(n):
        a = i / n * math.tau
        verts.append(V((math.cos(a) * 1.1, 5.0, math.sin(a) * 1.1)))
        cols.append(mix(LEATHER, SNOW, 0.25))
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, n + i, n + j, j))
    g.add(verts, faces, cols)
    for i in range(6):
        a = i / 6 * math.tau + 0.3
        g.tube([(math.cos(a) * 4.4, -.3, math.sin(a) * 4.4), (-math.cos(a) * 1.1, 7.0, -math.sin(a) * 1.1)],
               0.17, WOOD, seg=6)
    g.ball((0, 5.0, 0), 1.6, SNOW, sc=(1, 0.45, 1), rough=0.3)
    g.ball((0, 1.3, -3.55), 1.25, DARK, sc=(0.9, 1.35, 0.35))
    for i in range(10):
        a = i / 10 * math.tau
        g.ball((math.cos(a) * 4.4, 0.0, math.sin(a) * 4.4), 0.65, SNOW, rough=0.3, sub=1, seed=i)
    return g


def campfire():
    g = Geo()
    for i in range(9):
        a = i / 9 * math.tau
        g.ball((math.cos(a) * 1.6, 0.15, math.sin(a) * 1.6), 0.48, ROCK, rough=0.3, seed=i, snow=0.6)
    for i in range(4):
        a = i / 4 * math.pi
        d = V((math.cos(a) * 1.2, 0, math.sin(a) * 1.2))
        g.tube([-d + V((0, .25, 0)), d + V((0, .55, 0))], 0.22, WOOD_D, seg=7)
    for i, (r, h, c) in enumerate([(0.8, 2.6, LAVA), (0.55, 1.9, FIRE), (0.32, 1.2, AMBER_L)]):
        g.tube([(0, .4, 0), (0, .4 + h * .35, 0), (.1 * i, .4 + h, 0)], [r * .6, r, 0.02], c, seg=8, glow=1)
    return g


def nest(seed=0):
    g = Geo()
    rnd = random.Random(seed)
    for i in range(26):
        a = i / 26 * math.tau
        b = a + 0.75
        g.tube([(math.cos(a) * 2.1, rnd.uniform(.2, .7), math.sin(a) * 2.1),
                (math.cos(b) * 2.0, rnd.uniform(.2, .9), math.sin(b) * 2.0)], 0.17, WOOD if i % 2 else WOOD_D, seg=5)
    cols = [rgb(0xF5ECD2), rgb(0xCDE3C4), rgb(0xECCB9E)]
    for k in range(3):
        a = k * 2.1 + seed
        p = V((math.cos(a) * .85, 1.05, math.sin(a) * .85))
        g.ball(p, 0.72, cols[k], sc=(1, 1.32, 1))
        for i in range(5):
            d = V((math.cos(i * 2.5), math.sin(i * 1.7) * .8, math.sin(i * 2.5))).normalized()
            g.ball(p + V((d.x * .68, d.y * .9, d.z * .68)), 0.14, mix(cols[k], LEATHER, .55), sub=1)
    return g


def egg(col=rgb(0xF5ECD2), spot=GREEN):
    g = Geo()
    g.ball((0, 0, 0), 0.95, col, sc=(1, 1.3, 1), sub=3)
    for i in range(11):
        d = V((math.cos(i * 2.4), 1 - 2 * (i + .5) / 11, math.sin(i * 2.4)))
        k = math.sqrt(max(0, 1 - d.y * d.y))
        g.ball((d.x * k * .9, d.y * 1.18, d.z * k * .9), 0.22, spot, sub=1)
    return g


def item_egg():
    """Caja de objeto: huevo sobre aro de ámbar."""
    g = egg()
    for i in range(20):
        a = i / 20 * math.tau
        b = (i + 1) / 20 * math.tau
        g.tube([(math.cos(a) * 1.25, -1.05, math.sin(a) * 1.25), (math.cos(b) * 1.25, -1.05, math.sin(b) * 1.25)],
               0.17, AMBER, seg=6, cap=False, glow=1)
    return g


def attack_egg():
    g = egg(rgb(0xE8564A), YELLOW)
    for i in range(8):
        a = i / 8 * math.tau
        g.tube([(math.cos(a) * .9, 0, math.sin(a) * .9), (math.cos(a) * 1.5, .1, math.sin(a) * 1.5)], [0.22, 0.02],
               BONE, seg=6)
    return g


def chest():
    g = Geo()
    g.box((0, -0.35, 0), (2.6, 1.3, 1.8), WOOD, bevel=0.18)
    g.tube([(-1.3, 0.3, 0), (1.3, 0.3, 0)], 0.9, WOOD_D, seg=14)
    for x in (-0.85, 0.85):
        g.box((x, -0.35, 0), (0.24, 1.36, 1.86), AMBER, bevel=0.04)
        g.tube([(x - .12, .3, 0), (x + .12, .3, 0)], 0.94, AMBER, seg=14)
    g.ball((0, 0.2, -0.95), 0.28, AMBER_L, glow=1)
    return g


def coin():
    """Ámbar con huella."""
    g = Geo()
    g.tube([(0, 0, -0.17), (0, 0, 0.17)], 0.85, AMBER, seg=18, glow=1)
    for z in (-0.19, 0.19):
        ring = [(math.cos(i / 18 * math.tau) * .72, math.sin(i / 18 * math.tau) * .72, z) for i in range(19)]
        g.tube(ring, 0.11, AMBER_L, seg=6, cap=False, glow=1)
        g.ball((0, -0.16, z), 0.24, rgb(0xC2710A), sc=(1, 1, .4), glow=1)
        for x, y in ((-.28, .15), (0, .32), (.28, .15)):
            g.ball((x, y, z), 0.13, rgb(0xC2710A), sc=(1, 1.4, .4), glow=1)
    return g


def shop(col):
    """Puesto de trueque: toldo de cuero sobre cajón, con símbolo."""
    g = Geo()
    g.box((0, -0.55, 0), (2.3, 1.0, 1.5), WOOD, bevel=0.14)
    for x in (-1.15, 1.15):
        g.tube([(x, -1.1, 0.6), (x, 1.5, 0.6)], 0.11, BONE, seg=7)
    for i in range(6):
        x0, x1 = -1.4 + i * 0.467, -1.4 + (i + 1) * 0.467
        c = col if i % 2 == 0 else SNOW
        g.poly([(x0, 1.55, 0.75), (x1, 1.55, 0.75), (x1, 1.0, -0.85), (x0, 1.0, -0.85)], c)
        g.poly([(x0, 1.0, -0.85), (x1, 1.0, -0.85), ((x0 + x1) / 2, 0.68, -0.86)], c)
    g.ball((0, 0.3, 0), 0.5, col, rough=0.1, glow=1)
    return g


def ramp():
    """Trampolín de nieve con borde de hielo (7 m)."""
    g = Geo()
    n = 8
    verts, faces, cols = [], [], []
    for i in range(n + 1):
        t = i / n
        z = -3.6 + t * 7.0
        y = 1.55 * t ** 1.7
        for x, yy in ((-4.0, 0), (-3.5, y), (3.5, y), (4.0, 0)):
            verts.append(V((x, yy, z)))
            stripe = (i % 2 == 0)
            cols.append((BLUE if stripe else SNOW) if yy > 0 else SNOW_SH)
    for i in range(n):
        for j in range(3):
            a = i * 4 + j
            faces.append((a, a + 4, a + 5, a + 1))
    end = n * 4
    faces.append((end, end + 3, end + 2, end + 1))
    g.add(verts, faces, cols)
    g.tube([(-3.55, 1.55, 3.4), (3.55, 1.55, 3.4)], 0.22, AMBER, seg=8, glow=1)
    for x in (-3.8, 3.8):
        g.tube([(x, -.2, 3.3), (x, 2.7, 3.4)], 0.16, BONE, seg=7)
        g.poly([(x, 2.7, 3.4), (x + .9, 2.45, 3.4), (x, 2.15, 3.4)], RED)
    return g


def boost():
    g = Geo()
    g.box((0, 0.0, 0), (4.3, 0.12, 8.2), ICE_D, glow=1)
    for k in range(3):
        z = -2.6 + k * 2.4
        for x in (-1, 1):
            g.add([V((0, .1, z + 1.3)), V((x * 1.8, .1, z - .2)), V((x * 1.8, .1, z - 1.0)), V((0, .1, z + .4))],
                  [(0, 1, 2, 3) if x > 0 else (3, 2, 1, 0)], AMBER_L, glow=1)
    for x in (-2.25, 2.25):
        g.tube([(x, .1, -4.1), (x, .1, 4.1)], 0.17, SNOW, seg=6, glow=1)
    return g


def obstacle_rock():
    g = Geo()
    g.ball((0, 0.1, 0), 1.35, ROCK_D, sc=(1.15, 0.95, 1), rough=0.4, sub=3, seed=4, snow=0.5)
    for i, a in enumerate((0.4, 2.3, 4.5)):
        g.tube([(math.cos(a) * .7, .5, math.sin(a) * .7), (math.cos(a) * 1.2, 1.7, math.sin(a) * 1.2)], [0.3, 0.02],
               ICE, seg=5)
    return g


def hazard():
    """Bloque de hielo con fósil."""
    g = Geo()
    g.box((0, -0.1, 0), (2.2, 2.2, 2.0), ICE, bevel=0.45, rot=rot(0.1, 0.5, 0.08))
    pts = [(math.cos(t) * (0.15 + t * .1), math.sin(t) * (0.15 + t * .1), -1.25) for t in [i * .45 for i in range(17)]]
    g.tube(pts, [0.06 + i * .008 for i in range(17)], BONE_D, seg=6)
    g.ball((0, 1.05, 0), 1.0, SNOW, sc=(1.1, 0.35, 1.1), rough=0.35)
    return g


def roller():
    g = Geo()
    g.ball((0, 0, 0), 1.8, SNOW, rough=0.22, sub=3, seed=3)
    for i in range(9):
        d = V((noise.noise(V((i, 0, 0))), noise.noise(V((0, i * 1.3, 0))), noise.noise(V((0, 0, i * .7))))).normalized()
        g.ball(d * 1.65, 0.45, mix(SNOW_SH, ICE, .4), rough=0.35, sub=1, seed=i)
    return g


def target():
    """Aro de entrega."""
    g = Geo()
    for r, c in ((1.55, AMBER), (1.15, SNOW)):
        ring = [(math.cos(i / 24 * math.tau) * r, math.sin(i / 24 * math.tau) * r, 0) for i in range(25)]
        g.tube(ring, 0.22 if r > 1.3 else 0.1, c, seg=8, cap=False, glow=1)
    g.ball((0, -1.55, 0), 0.4, BONE)
    return g


def gate(finish):
    """Portal de salida o meta, de hueso y troncos (pista de 24 m)."""
    g = Geo()
    for x in (-13.4, 13.4):
        g.tube([(x, -1, 0), (x * 0.99, 8.4, 0)], [0.75, 0.55], WOOD, seg=10)
        for y in (1.2, 4.2, 7.2):
            g.tube([(x, y, 0), (x, y + .45, 0)], 0.82, LEATHER, seg=10)
        g.ball((x, 9.1, 0), 0.95, BONE, sc=(1, 1.1, 1))
        for s in (-1, 1):
            g.ball((x + s * .33, 9.25, -.82), 0.2, DARK)
            g.tube([(x + s * .6, 9.7, 0), (x + s * 1.5, 10.9, 0)], [0.28, 0.03], BONE_D, seg=6)
        g.ball((x, -.1, 0), 1.7, SNOW, sc=(1, .55, 1), rough=0.3)
    g.tube([(-13.4, 7.9, 0), (0, 8.9, 0), (13.4, 7.9, 0)], 0.42, BONE, seg=10)
    for i in range(20):
        x = -11.4 + i * 1.2
        y = 8.55 + (1 - (x / 13.4) ** 2) * 0.35 - 0.4
        cols = [DARK, SNOW] if finish else [RED, YELLOW, BLUE, GREEN]
        g.poly([(x - .52, y, 0), (x + .52, y, 0), (x, y - 1.35, 0)], cols[i % len(cols)])
    if finish:
        for i in range(16):
            for j in range(2):
                g.box((-6 + i * .8, 9.6 + j * .8, 0), (.8, .8, .3), DARK if (i + j) % 2 else SNOW)
    return g


def chevron(left):
    g = Geo()
    g.tube([(0, -.6, 0), (0, 1.7, 0)], 0.14, WOOD_D, seg=7)
    g.box((0, 2.1, 0), (2.4, 1.6, 0.22), rgb(0x2B2320), bevel=0.08)
    s = -1 if left else 1
    for k in (-0.55, 0.35):
        for dy in (-1, 1):
            g.tube([(s * (k + .5), 2.1, -.16), (s * k - s * .1, 2.1 + dy * .5, -.16)], 0.14, YELLOW, seg=6, glow=1)
    g.ball((0, 3.0, 0), 0.7, SNOW, sc=(1.8, 0.35, 0.6), rough=0.3)
    return g


def post():
    """Estaca del borde de pista."""
    g = Geo()
    g.tube([(0, -.6, 0), (0, 1.2, 0)], [0.17, 0.13], WOOD, seg=7)
    g.tube([(0, .75, 0), (0, 1.0, 0)], 0.18, RED, seg=7)
    g.ball((0, 1.25, 0), 0.22, SNOW, sc=(1, .6, 1))
    return g


def fence():
    """Cerca de troncos, 6 m a lo largo de Z."""
    g = Geo()
    for z in (-3, 0):
        g.tube([(0, -.7, z), (0, 1.5, z)], [0.28, 0.24], WOOD, seg=8)
        g.ball((0, 1.55, z), 0.32, SNOW, sc=(1, .6, 1))
    for y in (0.45, 1.05):
        g.tube([(0, y, -3.2), (0.05, y - .08, 0), (0, y, 3.0)], 0.16, WOOD_D, seg=7)
    g.tube([(0, 1.25, -3), (0, 1.17, 0), (0, 1.25, 3)], 0.07, SNOW, seg=5)
    return g


def cave(col=ROCK, inner=DARK):
    """Arco de cueva que cubre la pista (29 m de ancho)."""
    g = Geo()
    n = 20
    for layer, z in enumerate((-4.5, 0, 4.5)):
        for i in range(n + 1):
            a = i / n * math.pi
            x, y = math.cos(a) * 16.2, math.sin(a) * 11.5
            g.ball((x, y, z), 2.9, mix(col, ROCK_D, 0.35 * ((i + layer) % 3 == 0)), rough=0.35, sub=2,
                   seed=i + layer * 31, snow=0.55)
    for i in range(13):
        x = -10 + i * 1.7
        y = 11.5 * math.sqrt(max(0, 1 - (x / 16.2) ** 2)) - 2.3
        g.tube([(x, y, -5), (x, y - 1.0 - (i % 3) * .5, -5)], [0.3, 0.02], ICE, seg=6)
    return g


def waterfall():
    """Cascada congelada."""
    g = Geo()
    for i in range(11):
        x = -7 + i * 1.4
        h = 20 + 5 * noise.noise(V((i * .8, 2, 0)))
        g.tube([(x, h, 0), (x + .3, h * .6, -.8), (x, h * .25, -.6), (x, 0, -1.0)], [1.0, .8, 1.1, 1.5],
               mix(ICE, SNOW, (i % 3) * .3), seg=8)
        g.ball((x, h + .3, 0.4), 2.2, ROCK, rough=0.4, seed=i, snow=0.5)
    for i in range(8):
        g.ball((-8 + i * 2.3, 0, -1.8), 1.6, SNOW, sc=(1, .55, 1), rough=0.3, seed=i)
    return g


def ammonite():
    g = Geo()
    pts, radii = [], []
    for i in range(50):
        t = i * 0.26
        r = 0.3 * math.exp(0.19 * t)
        pts.append((math.cos(t) * r, 3 + math.sin(t) * r, 0))
        radii.append(0.12 + r * 0.26)
    g.tube(pts, radii, rgb(0xD9A468), seg=10, cols=[mix(rgb(0xD9A468), rgb(0x9C6434), (i % 4 < 2) * .8) for i in range(50)])
    g.ball((0, 0, 0), 2.4, SNOW, sc=(1.5, .45, .9), rough=0.3)
    return g


def turtle():
    g = Geo()
    g.ball((0, 3, 0), 7, rgb(0x3F8A5A), sc=(1.2, 0.62, 1), rough=0.12, sub=4, snow=0.82)
    for i in range(14):
        a = i * 2.4
        rr = 1.5 + (i % 3) * 2.0
        g.ball((math.cos(a) * rr * 1.2, 3 + 4.34 * math.sqrt(max(0, 1 - (rr / 7) ** 2)), math.sin(a) * rr),
               1.2, rgb(0x2C6A48), sc=(1, .3, 1), sub=2)
    g.ball((-10.5, 3.6, 0), 2.6, rgb(0x8CC56A), sc=(1.25, .95, .95), sub=3)
    for s in (-1, 1):
        g.ball((-12.6, 4.6, s * 1.6), 0.55, SNOW)
        g.ball((-13.0, 4.65, s * 1.75), 0.3, DARK)
        for x in (-5, 5):
            g.ball((x, 1.0, s * 6.6), 2.2, rgb(0x8CC56A), sc=(1.5, .4, .9))
    return g


def pterosaur(wing=0.0):
    """Pterosaurio (planeando). `wing` levanta las alas."""
    g = Geo()
    body, mem, crest = rgb(0x9A5E46), rgb(0x6E3E38), rgb(0xF0B452)
    g.ball((0, 0, 0), 1.0, body, sc=(0.75, 0.7, 1.9), sub=3)
    g.tube([(0, .2, -1.4), (0, .9, -2.2)], [0.5, 0.36], body, seg=8)
    g.ball((0, 1.0, -2.55), 0.65, body, sc=(1, .95, 1.15), sub=3)
    g.tube([(0, .95, -3.0), (0, .65, -4.9)], [0.34, 0.03], crest, seg=8)
    g.tube([(0, 1.45, -2.2), (0, 2.2, -0.9)], [0.3, 0.03], mix(crest, RED, .5), seg=6)
    for s in (-1, 1):
        g.ball((s * .5, 1.2, -2.9), 0.17, SNOW)
        g.ball((s * .6, 1.22, -3.0), 0.09, DARK)
        pts = [(s * .4, .2, -.9), (s * 3.2, .5 + wing * .55, -1.2), (s * 7.4, .3 + wing * 1.5, -.1)]
        g.tube(pts, [0.24, 0.17, 0.04], body, seg=6)
        g.poly([pts[0], pts[1], (s * 2.6, .2 + wing * .4, 1.0), (s * .4, 0, 1.2)], mem)
        g.poly([pts[1], pts[2], (s * 4.6, .25 + wing * .8, .9), (s * 2.6, .2 + wing * .4, 1.0)], mix(mem, crest, .18))
        g.tube([(s * .35, -.35, 1.3), (s * .5, -.9, 2.3)], [0.16, 0.05], body, seg=5)
    return g


def volcano(snowy=True):
    """Cono del volcán, radio ~40 m y 46 m de alto."""
    g = Geo()
    n, rings = 40, 14
    verts, faces, cols = [], [], []
    for r in range(rings + 1):
        t = r / rings
        y = t * 46
        rad = 46 * (1 - t) ** 1.45 + 6.0
        for i in range(n):
            a = i / n * math.tau
            nz = noise.noise(V((math.cos(a) * 3, math.sin(a) * 3, t * 4)))
            rr = rad * (1 + nz * 0.13)
            verts.append(V((math.cos(a) * rr, y - 3, math.sin(a) * rr)))
            sn = t + noise.noise(V((math.cos(a) * 7, math.sin(a) * 7, t * 2))) * 0.28
            cols.append(mix(ROCK_D, SNOW, (sn - 0.38) * 5) if snowy else mix(rgb(0x3B2C30), ROCK_D, nz + .5))
    for r in range(rings):
        for i in range(n):
            a, b = r * n + i, r * n + (i + 1) % n
            faces.append((a, a + n, b + n, b))
    g.add(verts, faces, cols)
    g.ball((0, 42.5, 0), 5.6, LAVA, sc=(1, .35, 1), rough=0.2, sub=3, glow=1)
    for k in range(3):
        a = k * 2.3 + .5
        pts = []
        for i in range(8):
            t = 0.93 - i * 0.07
            rad = 46 * (1 - t) ** 1.45 + 6.6
            aa = a + math.sin(i * 1.3 + k) * 0.08
            pts.append((math.cos(aa) * rad * 1.02, t * 46 - 3, math.sin(aa) * rad * 1.02))
        g.tube(pts, [1.3 - i * .13 for i in range(8)], FIRE, seg=6, glow=1)
    for k in range(6):
        g.ball((k * 2.6, 52 + k * 5.5, k * .8), 4 + k * 1.2, mix(rgb(0x8C93A0), SNOW, k / 7), rough=0.3, sub=3,
               seed=k, glow=1)
    return g


def mountain(seed=0, kind="pico"):
    """Montaña de fondo, unos 110 m de radio y 90 de alto."""
    g = Geo()
    n, rings = 36, 16
    rnd = random.Random(seed)
    verts, faces, cols = [], [], []
    peaks = [(0, 0, 90, 100)]
    if kind == "torres":
        peaks = [(-28, 0, 118, 34), (2, 10, 138, 30), (30, -6, 110, 32), (0, 0, 52, 110)]
    elif kind == "macizo":
        peaks = [(-45, 0, 66, 80), (10, 12, 88, 90), (60, -8, 58, 70)]
    for px, pz, h, rad in peaks:
        base = len(verts)
        sharp = 0.55 if (kind == "torres" and rad < 60) else 1.15
        for r in range(rings + 1):
            t = r / rings
            y = t * h
            rr = rad * (1 - t ** (1 / sharp)) if sharp < 1 else rad * (1 - t) ** sharp
            for i in range(n):
                a = i / n * math.tau
                nz = noise.noise(V((math.cos(a) * 2.6 + seed, math.sin(a) * 2.6, t * 3.2 + px)))
                nz2 = noise.noise(V((math.cos(a) * 8, math.sin(a) * 8 + seed, t * 9)))
                k = 1 + nz * 0.42 + nz2 * 0.14
                yy = y + (noise.noise(V((i * .7, r * .9, seed))) * h * 0.035 if 0 < r < rings else 0)
                verts.append(V((px + math.cos(a) * max(rr * k, .4), yy - 6, pz + math.sin(a) * max(rr * k, .4))))
                snow = t + nz * 0.55 + nz2 * 0.45
                rockc = mix(ROCK_D, ROCK, nz2 * 2 + .5)
                if kind == "torres" and rad < 60:
                    cols.append(mix(mix(rgb(0x9C8A86), ROCK_D, nz2 * 2 + .3), SNOW, (snow - 1.0) * 5))
                else:
                    cols.append(mix(rockc, SNOW, (snow - 0.36) * 6))
        for r in range(rings):
            for i in range(n):
                a, b = base + r * n + i, base + r * n + (i + 1) % n
                faces.append((a, a + n, b + n, b))
    g.add(verts, faces, cols)
    return g


def moon():
    g = Geo()
    g.ball((0, 0, 0), 16, rgb(0xF2F0FF), sub=4, glow=1)
    for i in range(12):
        d = V((math.cos(i * 2.4) * .7, math.sin(i * 1.3) * .7, -1)).normalized()
        g.ball(d * 15.4, 1.6 + (i % 3), rgb(0xD6D2EE), sc=(1, 1, .5), sub=2, glow=1)
    return g


def crystal(seed=0):
    g = Geo()
    rnd = random.Random(seed)
    for i in range(6):
        h = 6.5 if i == 0 else rnd.uniform(2, 4.5)
        a = i * 1.26
        d = V((math.cos(a), 0, math.sin(a))) * (0 if i == 0 else 1.0)
        tip = d * 1.9 + V((0, h, 0))
        c = mix(ICE_D, ICE, rnd.random())
        g.tube([d * 0.6 + V((0, -.3, 0)), d.lerp(tip, .75), tip], [0.75, 0.6, 0.02], c, seg=5, glow=1 if i % 2 else 0)
    g.ball((0, -.2, 0), 2.0, SNOW, sc=(1.2, .35, 1.2), rough=0.3, seed=seed)
    return g


def ghost():
    g = Geo()
    c = rgb(0xDCE8FF)
    g.ball((0, 0.4, 0), 1.3, c, sc=(1, 1.15, 1), sub=3, glow=1)
    g.tube([(0, 0, 0), (0, -1.2, .1), (.5, -2.2, .6)], [1.2, .75, .02], c, seg=10, glow=1)
    for s in (-1, 1):
        g.ball((s * .45, .7, -1.15), 0.24, DARK, sc=(1, 1.4, .6), glow=1)
    return g


def lantern():
    g = Geo()
    g.tube([(0, -.5, 0), (0, 3.4, 0), (.9, 3.9, 0)], [0.2, 0.16, 0.1], BONE_D, seg=7)
    g.ball((1.0, 3.2, 0), 0.5, AMBER_L, sc=(1, 1.25, 1), glow=1)
    g.tube([(1.0, 3.9, 0), (1.0, 3.75, 0)], 0.3, WOOD_D, seg=8)
    return g


def arrow_ring():
    """Aro de fuego para trucos (pista completa)."""
    g = Geo()
    ring = [(math.cos(i / 36 * math.tau) * 13.5, math.sin(i / 36 * math.tau) * 13.5, 0) for i in range(37)]
    g.tube(ring, 0.45, BONE, seg=8, cap=False)
    for i in range(36):
        a = i / 36 * math.tau
        d = V((math.cos(a), math.sin(a), 0))
        g.tube([d * 13.7, d * 14.6, d * 15.6 + V((0, .7, 0))], [.55, .4, .02], FIRE if i % 2 else YELLOW, seg=6,
               glow=1)
    return g


def lava_rock(seed=0):
    g = Geo()
    g.ball((0, 3, 0), 1, rgb(0x3A2B34), sc=(2.4, 7, 2.4), rough=0.4, sub=3, seed=seed)
    for i in range(3):
        a = i * 2.1 + seed
        g.tube([(math.cos(a) * 2.2, 0, math.sin(a) * 2.2), (math.cos(a) * 1.6, 4 + i, math.sin(a) * 1.6),
                (math.cos(a + .4) * .9, 8, math.sin(a + .4) * .9)], [0.3, 0.2, 0.05], LAVA, seg=5, glow=1)
    return g


def catalog():
    """nombre -> (malla, distancia de oclusión)."""
    c = {
        "pino1": pine(1, 9), "pino2": pine(2, 11), "pino3": pine(3, 7), "pino_verde": pine(5, 9, snow=False),
        "araucaria1": araucaria(1, 13), "araucaria2": araucaria(2, 16), "seco1": dead_tree(1), "seco2": dead_tree(2, 10),
        "roca1": rock(1, 2.0), "roca2": rock(5, 2.8), "roca3": rock(9, 1.3, ROCK_W), "pared": cliff(1),
        "aguja": spire(2), "mata": bush(1), "monticulo": drift(2), "costilla": rib(), "craneo": skull(),
        "totem1": totem(0), "totem2": totem(2), "choza": hut(), "fogata": campfire(), "nido": nest(1),
        "cueva": cave(), "cueva_hielo": cave(rgb(0x9CCBEA)), "cascada": waterfall(), "amonite": ammonite(),
        "tortuga": turtle(), "ptero": pterosaur(0.6), "ptero2": pterosaur(-0.35), "volcan": volcano(True),
        "volcan_lava": volcano(False), "monte1": mountain(1), "monte2": mountain(4, "macizo"),
        "torres": mountain(7, "torres"), "luna": moon(), "cristal": crystal(1), "fantasma": ghost(),
        "farol": lantern(), "aro_fuego": arrow_ring(), "obsidiana": lava_rock(2),
        "portal": gate(False), "meta": gate(True), "flecha_izq": chevron(True), "flecha_der": chevron(False),
        "estaca": post(), "cerca": fence(),
        "moneda": coin(), "huevo_item": item_egg(), "huevo_ataque": attack_egg(), "cofre": chest(),
        "puesto_disparo": shop(RED), "puesto_objeto": shop(BLUE), "rampa": ramp(), "turbo": boost(),
        "obst_roca": obstacle_rock(), "obst_hielo": hazard(), "avalancha": roller(), "entrega": target(),
        "huevo_suelto": egg(),
    }
    return c
