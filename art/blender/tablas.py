"""Las 18 tablas (mismo orden que BOARDS en juego.html) -> assets/models/tablas.glb.

Cada tabla son dos mallas: `tabla_N` (fija) y `tabla_N_pintura` (franja que el
jugador puede pintar; se hornea en blanco y el juego la tiñe).
Largo en Z (adelante), 1,9 de ancho y 5,4 de largo; la cara de arriba en y = 0.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib
from lib import *  # noqa: F401,F403
from mathutils import Vector as V

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HALF_L, HALF_W = 2.7, 0.95


def outline(shape):
    """Contorno (x, z) de la tabla."""
    n = 40
    pts = []
    for side in (1, -1):
        for i in range(n // 2 + 1):
            t = i / (n // 2)
            z = (t * 2 - 1) * HALF_L * side
            u = abs(z) / HALF_L
            w = HALF_W * max(0.0, 1 - u ** shape["punta"]) ** 0.5 * (1 - shape["cintura"] * (1 - u * u))
            if shape.get("sierra"):
                w *= 1 + 0.14 * ((i % 3) == 0) * (u < 0.85)
            pts.append((w * side, z))
    out = []
    for p in pts:
        if not out or (V((p[0], 0, p[1])) - V((out[-1][0], 0, out[-1][1]))).length > 0.02:
            out.append(p)
    return out


def lift(z):
    u = abs(z) / HALF_L
    return max(0.0, u - 0.62) ** 2 * (3.6 if z > 0 else 2.2)


def deck(shape, top, edge, under):
    g = Geo()
    pts = outline(shape)
    n = len(pts)
    layers = [(1.0, 0.0, top), (1.04, -0.06, edge), (1.0, -0.2, edge), (0.9, -0.24, under)]
    verts, cols, faces = [], [], []
    for k, dy, c in layers:
        for x, z in pts:
            verts.append(V((x * k, dy + lift(z), z)))
            cols.append(c)
    for l in range(len(layers) - 1):
        for i in range(n):
            j = (i + 1) % n
            faces.append((l * n + i, l * n + j, (l + 1) * n + j, (l + 1) * n + i))
    # tapas en franjas para que sigan la curva de las puntas
    half = n // 2
    for base, flip in ((0, False), ((len(layers) - 1) * n, True)):
        order = sorted(range(n), key=lambda i: (verts[base + i].z, verts[base + i].x))
        left = [i for i in order if verts[base + i].x <= 0]
        right = [i for i in order if verts[base + i].x > 0]
        a = b = 0
        while a < len(left) - 1 or b < len(right) - 1:
            use_left = b >= len(right) - 1 or (a < len(left) - 1 and verts[base + left[a + 1]].z <= verts[base + right[b + 1]].z)
            if use_left:
                tri = (left[a], right[b], left[a + 1])
                a += 1
            else:
                tri = (left[a], right[b], right[b + 1])
                b += 1
            p0, p1, p2 = (verts[base + i] for i in tri)
            up = (p1 - p0).cross(p2 - p0).y > 0
            if up == flip:
                tri = tri[::-1]
            faces.append(tuple(base + i for i in tri))
    # orienta el canto hacia fuera
    a, b, c = (verts[i] for i in faces[0][:3])
    if (b - a).cross(c - a).dot(V((a.x, 0, a.z))) < 0:
        side = (len(layers) - 1) * n
        faces[:side] = [f[::-1] for f in faces[:side]]
    g.add(verts, faces, cols)
    return g


def flat(g, pts, col, dy=0.02, glow=0):
    """Dibujo plano sobre la tabla, visto desde arriba."""
    v = [V((x, lift(z) + dy, z)) for x, z in pts]
    if (v[1] - v[0]).cross(v[2] - v[0]).y < 0:
        v = v[::-1]
    g.add(v, [tuple(range(len(v)))], col, glow)


def stripe(width, z0, z1):
    g = Geo()
    n = 14
    for x in (-1, 1):
        for i in range(n):
            a, b = z0 + (z1 - z0) * i / n, z0 + (z1 - z0) * (i + 1) / n
            flat(g, [(x * 0.5 - width / 2, a), (x * 0.5 + width / 2, a), (x * 0.5 + width / 2, b),
                     (x * 0.5 - width / 2, b)], V((1, 1, 1)), 0.015)
    return g


def diamond(g, z, rx, rz, col, dy=0.03, glow=0):
    flat(g, [(0, z - rz), (rx, z), (0, z + rz), (-rx, z)], col, dy, glow)


def board(i):
    stone, wood, bone = rgb(0x8E94A3), rgb(0xA86F3D), rgb(0xE9DCBA)
    fam, lvl = (i // 3, i % 3) if i < 9 else (3, 0)
    shape = {"punta": 4.0, "cintura": 0.12}
    if fam == 0:  # piedra: veloz, puntiaguda
        shape = {"punta": 2.4, "cintura": 0.06}
        g = deck(shape, mix(stone, rgb(0x5B6175), lvl * .4), rgb(0x4A4F60), rgb(0x3A3E4C))
        for k in range(-3, 4):
            diamond(g, k * 0.62, 0.17 + 0.03 * lvl, 0.26, [rgb(0x4A4F60), rgb(0x55B8E8), AMBER][lvl], glow=lvl > 0)
    elif fam == 1:  # madera: vetas
        g = deck(shape, mix(wood, rgb(0x7A4522), lvl * .45), WOOD_D, rgb(0x4E321E))
        for x in (-0.72, -0.24, 0.24, 0.72):
            flat(g, [(x - .02, -2.0), (x + .02, -2.0), (x + .07, 2.0), (x + .03, 2.0)], WOOD_D, 0.02)
        for k in range(lvl + 1):
            z = 0.9 - k * 0.8
            diamond(g, z, 0.45, 0.3, GREEN)
            diamond(g, z, 0.2, 0.14, SNOW, 0.04)
    elif fam == 2:  # hueso: trucos, con costillas
        shape = {"punta": 5.0, "cintura": 0.22}
        g = deck(shape, mix(bone, rgb(0xD8B9E8), lvl * .35), BONE_D, rgb(0x8E7D5C))
        for k in range(-3, 4):
            for s in (-1, 1):
                g.tube([(0, .03, k * .55), (s * .45, .07, k * .55 + .1), (s * .7, .03, k * .55 - .18)],
                       [.08, .06, .02], BONE_D, seg=6)
        g.tube([(0, .05, -1.9), (0, .08, 1.9)], 0.11, BONE, seg=8)
        for s in (-1, 1)[: max(1, lvl)]:
            g.ball((0, .12, s * 2.05), .22, [BONE, AMBER, RED][lvl], sc=(1.3, .6, 1))
    else:
        k = i - 9
        specs = [  # tapa, canto, fondo, forma
            (rgb(0xC9A66B), rgb(0x8A6A3A), rgb(0x5E4A2C), {"punta": 3.2, "cintura": .1}),      # fósil
            (rgb(0x9A5E46), rgb(0xF0B452), rgb(0x6E3E38), {"punta": 1.7, "cintura": .26, "sierra": 1}),  # pteranodon
            (ICE, SNOW, ICE_D, {"punta": 2.0, "cintura": .04}),                                # glaciar
            (rgb(0x46405C), rgb(0x2A2538), rgb(0x1C1826), {"punta": 3.0, "cintura": .08}),     # meteorito
            (AMBER, rgb(0xC2710A), rgb(0x8A4A08), {"punta": 4.0, "cintura": .16}),             # ámbar
            (rgb(0x3A2226), LAVA, DARK, {"punta": 2.2, "cintura": .14, "sierra": 1}),          # volcán
            (rgb(0x4F8A45), BONE, rgb(0x2E5430), {"punta": 2.6, "cintura": .3, "sierra": 1}),  # raptor
            (rgb(0x6B3FA0), rgb(0x2FC4B2), rgb(0x3C2260), {"punta": 3.6, "cintura": .18}),     # chamán
            (rgb(0x17141F), rgb(0x8E5CFF), rgb(0x0C0A12), {"punta": 1.8, "cintura": .1}),      # obsidiana
        ]
        top, edge, under, shape = specs[k]
        g = deck(shape, top, edge, under)
        if k == 0:  # espiral de amonite
            pts = [(math.cos(t * .5) * (.05 + t * .028), .05, math.sin(t * .5) * (.05 + t * .028)) for t in range(25)]
            g.tube(pts, [.03 + t * .003 for t in range(25)], rgb(0x6B4F2A), seg=6)
        elif k == 1:
            for s in (-1, 1):
                flat(g, [(0, .5), (s * .85, -.3), (s * .5, -.35), (s * .62, -.9), (0, -.4)], AMBER_L, 0.03)
            diamond(g, 1.3, .22, .5, RED)
        elif k == 2:
            for z, r in ((-1.2, .35), (0, .6), (1.25, .4)):
                diamond(g, z, r * .7, r, SNOW, glow=1)
                diamond(g, z, r * .3, r * .45, ICE_D, 0.04, glow=1)
        elif k == 3:
            for j in range(9):
                g.ball((math.cos(j * 2.4) * .55, .02, -1.8 + j * .45), .1 + .06 * (j % 3), FIRE if j % 3 == 0 else ROCK,
                       sc=(1, .4, 1), glow=j % 3 == 0, sub=1)
        elif k == 4:
            for x, z in ((-.3, .5), (0, .75), (.3, .5)):
                g.ball((x, .02, z), .14, rgb(0x9A5A06), sc=(1, .2, 1.4))
            g.ball((0, .02, .05), .3, rgb(0x9A5A06), sc=(1, .2, 1))
        elif k == 5:
            for s in (-1, 1):
                pts = [(s * .1, .03, -2.2), (s * .45, .03, -1.0), (s * .15, .03, 0.1), (s * .5, .03, 1.3), (0, .06, 2.2)]
                g.tube(pts, [.05, .09, .07, .09, .02], FIRE, seg=6, glow=1)
        elif k == 6:
            for j in range(3):
                for s in (-1, 1):
                    flat(g, [(s * .12, .9 - j * .9), (s * .7, .4 - j * .9), (s * .15, .55 - j * .9)], BONE, 0.03)
        elif k == 7:
            for j in range(-3, 4):
                diamond(g, j * .55, .5 - abs(j) * .08, .2, [rgb(0x2FC4B2), AMBER][j % 2], glow=1)
        else:
            for s in (-1, 1):
                g.tube([(s * .15, .04, -2.3), (s * .6, .04, 0), (s * .15, .04, 2.3)], [.02, .07, .02], rgb(0x8E5CFF),
                       seg=6, glow=1)
            diamond(g, 0, .3, .7, rgb(0x54E0FF), glow=1)
    return g, stripe(0.14, -1.7, 1.7)


if __name__ == "__main__":
    lib.reset()
    for i in range(18):
        for name, geo in zip((f"tabla_{i}", f"tabla_{i}_pintura"), board(i)):
            paint = name.endswith("pintura")
            cols = lib.bake(geo, ao_dist=0.5, ao=0.35, shadow=False)
            if paint:  # solo la luz; el color lo pone el juego
                cols = [V((min(1, c.x * 1.05),) * 3) for c in cols]
            lib.to_object(name, geo, cols)
    lib.export(os.path.join(ROOT, "assets", "models", "tablas.glb"))
    print("tablas ok")
