"""Las 15 pistas -> assets/pistas/pista_N.glb (terreno horneado) y pista_N.json (dónde va cada elemento).

El recorrido es el mismo del juego (función `point` de juego.html): aquí solo se
construye lo que se ve. Uso: python art/blender/pistas.py [número ...]
"""
import json
import math
import os
import random
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib
from lib import *  # noqa: F401,F403
from mathutils import Vector as V, noise

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "assets", "pistas")
HALF = 13.0
DS = 4.0          # separación de filas
CHUNK = 160.0     # largo de cada trozo


def tracks():
    src = open(os.path.join(ROOT, "juego.html"), encoding="utf-8").read()
    block = src[src.index("const TRACKS=["):]
    block = block[: block.index("\n];")]
    out = []
    for line in block.split("\n")[1:]:
        f = dict(re.findall(r"(id|length|difficulty|snow|theme|boss|skill):'?([\w]+)'?", line))
        out.append(dict(id=int(f["id"]), length=float(f["length"]), difficulty=int(f["difficulty"]),
                        snow=int(f["snow"], 16), theme=f["theme"]))
    assert len(out) == 15, "se esperaban 15 pistas"
    return out


class Path:
    """Igual que `point` en el juego."""

    def __init__(self, t):
        i = t["id"]
        self.i, self.L = i, t["length"]
        self.a, self.b = 48 + (i % 4) * 7, 12 + (i % 3) * 5
        self.l1, self.l2 = 520 + (i % 5) * 55, 240 + (i % 4) * 30
        self.slope = .3 + t["difficulty"] * .035

    def fx(self, v):
        return (self.a * math.sin(v * math.tau / self.l1 + self.i) * min(1, .25 + abs(v) / 250)
                + self.b * math.sin(v * math.tau / self.l2 + self.i * 2.3))

    def y(self, s):
        return -self.slope * s + 2.4 * math.sin(s / 47 + self.i) + 5 * math.sin(s / 170)

    def d(self, s):
        return (self.fx(s + 1) - self.fx(s - 1)) / 2

    def point(self, s, x=0.0, h=0.0):
        d = self.d(s)
        n = math.hypot(d, 1)
        # lejos de la pista el terreno va recto en el mundo para que no se pliegue en las curvas
        k = max(0.0, min(1.0, 1 - (abs(x) - 18) / 30))
        return V((self.fx(s) - x * (k / n + (1 - k)), self.y(s) + h, s + x * d / n * k))

    def heading(self, s):
        return math.atan2(self.d(s), 1.0)


def fbm(x, y):
    return noise.noise(V((x, y, 0.3))) + .5 * noise.noise(V((x * 2.3, y * 2.3, 1.7)))


class Track:
    def __init__(self, t):
        self.t, self.id, self.L = t, t["id"], t["length"]
        self.p = Path(t)
        self.rnd = random.Random(t["id"] * 977 + 11)
        self.props = {}
        self.casters = []  # (x, z, radio) para las sombras del suelo
        i = self.id
        self.sea = i == 1
        self.lava = i in (7, 14)
        self.canyon = i == 5
        self.night = i in (8, 9, 14)

    # ---------- perfil del terreno ----------
    def height(self, s, x):
        ax = abs(x)
        if ax <= HALF:
            return 0.0
        if ax <= 17:
            u = (ax - HALF) / 4
            return math.sin(u * math.pi * .8) * (1.5 + .5 * math.sin(s * .07 + x))
        base = 0.88
        far = ax - 17
        if self.canyon:
            h = base + min(far, 14) * .65 - max(0, far - 40) * .25
        elif self.sea:
            h = base - far * .62 if far < 16 else -9.0 - (far - 16) * .05
        elif self.lava and far < 34:
            h = base - min(far, 9) * 1.0
        elif self.lava:
            h = base - 9 + min(far - 34, 20) * .5
        else:
            h = base - min(far, 60) * .11 + max(0, far - 62) * .16
        return h + fbm(s * .025, x * .05) * min(1, far / 14) * 3.2

    def ground(self, s, x, h=0.0):
        return self.p.point(s, x, self.height(s, x) + h)

    def add(self, name, pos, ry=0.0, sc=1.0, shadow=0.0):
        self.props.setdefault(name, []).append([round(pos.x, 2), round(pos.y, 2), round(pos.z, 2),
                                                round(ry, 3), round(sc, 3)])
        if shadow:
            self.casters.append((pos.x, pos.z, shadow * sc))

    def put(self, name, s, x, h=0.0, ry=None, sc=1.0, shadow=0.0, face=False):
        """Coloca sobre el terreno. face: gira con la pista (+ry)."""
        yaw = self.p.heading(s)
        ry = yaw if ry is None else (yaw + ry if face else ry)
        self.add(name, self.ground(s, x, h), ry, sc, shadow)

    def each(self, start, step, fn, end=None):
        s, k = start, 0
        while s < (end if end is not None else self.L - 30):
            fn(s, k, 1 if k % 2 else -1)
            s += step
            k += 1

    # ---------- decoración ----------
    def forest(self, names, spacing, near=18.5, far=85, sc=(0.75, 1.25)):
        r = self.rnd
        s = -40.0
        while s < self.L + 160:
            for side in (-1, 1):
                u = r.random()
                x = side * (near + (far - near) * u * u)
                if (self.sea and abs(x) > 27) or (self.lava and 20 < abs(x) < 54):
                    continue
                if self.canyon and abs(x) < 34:
                    continue
                self.put(r.choice(names), s + r.uniform(-3, 3), x, -.15, r.uniform(0, 6.28),
                         r.uniform(*sc), shadow=2.6)
            s += spacing * r.uniform(.7, 1.3)

    def dress(self):
        i, L, put, r = self.id, self.L, self.put, self.rnd
        W = HALF
        # salida, meta, bordes y señales
        self.add("portal", self.p.point(0), self.p.heading(0), 1.3)
        self.add("portal", self.p.point(-30), self.p.heading(-30), 0.9)
        self.add("meta", self.p.point(L), self.p.heading(L), 1.3)
        self.each(6, 14, lambda s, k, sd: [put("estaca", s, x * (W + .5), -.1) for x in (-1, 1)], L + 30)
        s = 70.0
        while s < L - 70:
            d = self.p.heading(s + 45) - self.p.heading(s)
            if abs(d) > .16:
                # la flecha va por fuera de la curva y apunta hacia dentro
                left = d < 0
                put("flecha_der" if not left else "flecha_izq", s, (1 if d > 0 else -1) * (W + 3.4), 0, 0, face=True)
            s += 42
        for a in range(int(L // 520) + 1):
            z0 = 180 + a * 520
            for k in range(14):
                if z0 + k * 6 < L - 40:
                    side = -1 if a % 2 else 1
                    put("cerca", z0 + k * 6, side * (W + 1.9), 0, 0, face=True)
        self.each(48, 62, lambda s, k, sd: [put("monticulo", s + r.uniform(-6, 6), x * (W + 3.6), -.25,
                                                r.uniform(0, 6.28), r.uniform(.6, 1.1)) for x in (-1, 1)])
        if not self.sea and not self.canyon:
            self.each(30, 34, lambda s, k, sd: put("mata", s, sd * (W + 3 + k % 4), -.05, r.uniform(0, 6.28),
                                                  r.uniform(.8, 1.4)))
        if not self.canyon:
            self.each(44, 71, lambda s, k, sd: put(("roca1", "roca2", "roca3")[k % 3], s, sd * (W + 6 + k % 5 * 3),
                                                  -.4, r.uniform(0, 6.28), r.uniform(.7, 1.3), shadow=2.4))
        # bosque propio de cada monte
        pines = ["pino1", "pino2", "pino3"]
        kinds = {0: (pines, 6.5), 1: (pines + ["pino_verde"], 11), 2: (pines, 12), 3: (pines + ["seco1"], 13),
                 4: (pines, 10), 5: (pines, 14), 6: (["araucaria1", "araucaria2"] * 2 + ["pino1"], 6.5),
                 7: (["araucaria1", "araucaria2", "seco2"], 9), 8: (["cristal", "pino1"], 14),
                 9: (["seco1", "seco2"], 7), 10: (["cristal", "pino3"], 14), 11: (pines, 7),
                 12: (pines, 9), 13: (pines, 8), 14: (["seco1", "obsidiana"], 12)}
        self.forest(*kinds[i])
        # montañas de fondo
        far_kind = {10: ["torres", "monte1"], 8: ["monte2"], 3: ["monte2", "monte1"], 14: ["monte2"]}
        names = far_kind.get(i, ["monte1", "monte2"])
        s, k = 0.0, 0
        while s < L + 500:
            for side in (-1, 1):
                name = names[(k + (side > 0)) % len(names)]
                sc = r.uniform(.75, 1.25) * (1.25 if name == "torres" else 1)
                pos = self.p.point(s + r.uniform(-60, 60), 0)
                pos.x += side * r.uniform(230, 300)
                pos.y -= 34
                self.add(name, pos, r.uniform(0, 6.28), sc)
            s += 250
            k += 1
        # monumento del final
        landmark = {0: "volcan", 3: "volcan", 7: "volcan", 13: "volcan", 14: "volcan_lava", 10: "torres"}
        if i in landmark:
            pos = self.p.point(L + 330, 0)
            pos.y -= 8
            self.add(landmark[i], pos, r.uniform(0, 6.28), 2.2 if i != 10 else 1.3)
        else:
            pos = self.p.point(L + 420, 0)
            pos.y -= 30
            self.add("monte2" if i % 2 else "monte1", pos, i, 1.7)

        def statue(kind, start, step, x=48, sc=1.0):
            self.each(start, step, lambda s, k, sd: self.put("dino:" + kind, s, sd * (x + k % 3 * 6), -.4,
                                                             sd * 1.57, sc, shadow=6, face=True))

        def pteros(start, step, h=24, x=20):
            self.each(start, step, lambda s, k, sd: self.add("ptero", self.p.point(s, sd * (x + k % 3 * 9), h + k % 4 * 4),
                                                             r.uniform(0, 6.28), 1.2))

        pteros(95, 260)
        arch = lambda name, s, sc=1.0: self.add(name, self.p.point(s), self.p.heading(s), sc)
        if i == 0:
            statue("atacamatitan", 190, 620, sc=1.0)
            self.each(120, 190, lambda s, k, sd: put("totem1" if k % 2 else "totem2", s, sd * (W + 5), 0, 0, face=True, shadow=2))
            put("fogata", 24, W + 4)
        if i == 1:
            self.each(80, 130, lambda s, k, sd: put("amonite", s, sd * (W + 5.5), -.2, sd * 1.57, 1.0, face=True, shadow=2))
            self.add("tortuga", self.p.point(L * .35, -58, -8), self.p.heading(L * .35) + 1.57, 1.6)
            self.add("tortuga", self.p.point(L * .72, 62, -8), self.p.heading(L * .72) - 1.57, 1.0)
            statue("arackar", 300, 900, x=24)
        if i == 2:
            self.each(60, 105, lambda s, k, sd: put("choza", s, sd * (W + 9 + k % 2 * 4), 0, -sd * 1.57, face=True, shadow=4))
            self.each(120, 170, lambda s, k, sd: (put("fogata", s, sd * (W + 5)), put("totem1", s + 12, -sd * (W + 5), 0, 0, face=True)))
            arch("cueva", L * .68)
        if i == 3:
            self.each(140, 190, lambda s, k, sd: arch("costilla", s + 45))
            self.each(70, 110, lambda s, k, sd: put("aguja", s, sd * (W + 15), -1, r.uniform(0, 6.28), 1 + k % 3 * .35, shadow=3))
        if i == 4:
            self.each(50, 75, lambda s, k, sd: put("nido", s, sd * (W + 6), .1, r.uniform(0, 6.28), shadow=2))
            self.each(60, 85, lambda s, k, sd: put("aguja", s, sd * (W + 17 + k % 3 * 6), -1, r.uniform(0, 6.28), 1.5 + k % 4 * .3, shadow=4))
            pteros(40, 90, h=11, x=15)
        if i == 5:
            for side in (-1, 1):
                self.each(-20, 14.5, lambda s, k, sd: self.add("pared", self.p.point(s, side * (W + 7.5), -.6),
                                                               self.p.heading(s) + (0 if side > 0 else math.pi),
                                                               1 + (k % 3) * .14), L + 60)
            self.each(130, 210, lambda s, k, sd: arch("costilla", s, 1.12))
        if i in (6, 7):
            statue("atacamatitan" if i == 7 else "arackar", 220, 560, x=30 if i == 6 else 62)
            arch("portal", L * .53, 1.05)
            put("cascada", L * .53, -34, -2, 1.57, face=True)
        if i == 7:
            self.each(90, 150, lambda s, k, sd: put("costilla", s, sd * (W + 10), -1, 1.2, .3, face=True))
            self.each(120, 200, lambda s, k, sd: put("nido", s, sd * (W + 6), .1))
        if i == 8:
            self.each(45, 58, lambda s, k, sd: put("cristal", s, sd * (W + 5 + k % 3), -.2, r.uniform(0, 6.28), .8 + k % 3 * .35))
            statue("gonkoken", 200, 700, x=30)
        if i == 9:
            pos = self.p.point(L * .5, 120, 110)
            pos.z = self.p.point(L * .5).z + 420
            self.add("luna", pos, 0, 2.0)
            self.each(120, 160, lambda s, k, sd: put("craneo", s, sd * (W + 8), -.3, -sd * 1.2, face=True, shadow=3))
            self.each(75, 120, lambda s, k, sd: put("costilla", s, sd * (W + 9), -1, 1.57, .32, face=True))
            self.each(55, 66, lambda s, k, sd: put("farol", s, sd * (W + 2.4), -.1, 0 if sd > 0 else 3.14, face=True))
            self.each(140, 180, lambda s, k, sd: self.add("fantasma", self.p.point(s, sd * (W + 5), 5), self.p.heading(s), 1.0))
        if i == 10:
            self.each(150, 330, lambda s, k, sd: arch("cueva_hielo", s))
            self.each(60, 75, lambda s, k, sd: put("cristal", s, sd * (W + 6), -.2, r.uniform(0, 6.28), 1.4 + k % 3 * .4))
        if i in (11, 12):
            self.each(34, 70 if i == 11 else 90, lambda s, k, sd: put("choza", s, sd * (W + 10), 0, -sd * 1.57, face=True, shadow=4))
            self.each(100, 140, lambda s, k, sd: put("totem1" if k % 2 else "totem2", s, sd * (W + 4.5), 0, 0, face=True))
        if i == 12:
            self.each(60, 120, lambda s, k, sd: put("nido", s, sd * (W + 5), .1))
        if i == 13:
            self.each(100, 150, lambda s, k, sd: self.add("aro_fuego", self.p.point(s, 0, 1.0), self.p.heading(s), 1.0))
        if i == 14:
            self.each(70, 95, lambda s, k, sd: put("obsidiana", s, sd * (W + 8), -.6, r.uniform(0, 6.28), 1.3, shadow=3))
            for k, f in enumerate((.35, .7)):
                pos = self.p.point(L * f, 0)
                pos.x += 170 * (1 if k else -1)
                pos.y -= 30
                self.add("volcan_lava", pos, k, 1.6)

    # ---------- terreno ----------
    def columns(self):
        xs = [13.0, 13.9, 15.0, 16.2, 17.6, 19.6, 22.5, 26, 30, 35, 42, 52, 66, 84, 110, 150]
        road = [0, 1.9, 3.7, 4.2, 4.7, 7.4, 9.35, 9.8, 10.25, 12.2]
        out = sorted({-v for v in xs + road} | set(xs + road))
        return out

    def color(self, s, x, row):
        snow = mix(lib.rgb(self.t["snow"]), lib.SNOW, .55)
        ax = abs(x)
        if ax <= HALF:
            c = mix(snow, lib.SNOW, .5)
            if row % 2:
                c = c * .968  # peinado de la pisanieves
            if abs(ax - 4.2) < .2:
                c = mix(c, lib.rgb(0x8FBFE8), .75)
            elif abs(ax - 9.8) < .2:
                c = mix(c, lib.rgb(0xA9D0F0), .5)
            elif ax > 12:
                c = mix(c, lib.rgb(0x9CC4EE), .55)
            return c * (1 - .03 * max(0, fbm(s * .09, x * .2)))
        c = mix(snow, lib.SNOW, .35 + fbm(s * .03, x * .06) * .5)
        c = mix(c, lib.SNOW_SH, max(0, fbm(s * .011 + 9, x * .02)))
        h = self.height(s, x)
        if self.canyon and ax > 24:
            c = mix(c, lib.ROCK_W, (fbm(s * .06, x * .1) + .1) * 1.5)
        if self.sea and h < -5:
            c = mix(c, lib.rgb(0xC9B48C), (-5 - h) / 2.5)
        if self.lava and 20 < ax < 54:
            c = mix(c, lib.rgb(0x3A2A2E), min(1, (ax - 20) / 4) * min(1, (54 - ax) / 4))
        if ax > 70:
            c = mix(c, lib.rgb(0xB8CCEC), (ax - 70) / 80)
        return c

    def terrain(self):
        cols_x = self.columns()
        n = len(cols_x)
        s0, s1 = -64.0, self.L + 240
        rows = int(math.ceil((s1 - s0) / DS)) + 1
        # rejilla de sombras
        grid = {}
        for cx, cz, cr in self.casters:
            sx, sz = cx - lib.SUN.x * cr * .9, cz - lib.SUN.z * cr * .9
            for gx in range(int((sx - cr * 2.6) // 8), int((sx + cr * 2.6) // 8) + 1):
                for gz in range(int((sz - cr * 2.6) // 8), int((sz + cr * 2.6) // 8) + 1):
                    grid.setdefault((gx, gz), []).append((sx, sz, cr))
        pts, cols = [], []
        lado = math.hypot(lib.SUN.x, lib.SUN.z)
        ux, uz = -lib.SUN.x / lado, -lib.SUN.z / lado
        for row in range(rows):
            s = s0 + row * DS
            for x in cols_x:
                p = self.ground(s, x)
                c = self.color(s, x, row)
                sh = 0.0
                for sx, sz, cr in grid.get((int(p.x // 8), int(p.z // 8)), ()):
                    # elipse alargada en la dirección contraria al sol, con borde difuso
                    dx, dz = p.x - sx, p.z - sz
                    largo, ancho = dx * ux + dz * uz, dz * ux - dx * uz
                    d = math.hypot(largo / (cr * 2.1), ancho / (cr * 1.25))
                    if d < 1:
                        sh = max(sh, (1 - d * d) ** 1.5)
                    # oclusión ambiental: la nieve se oscurece pegada a la base del objeto
                    base = math.hypot(dx - lib.SUN.x * cr * .9, dz - lib.SUN.z * cr * .9) / cr
                    if base < 1:
                        sh = max(sh, .85 * (1 - base * base))
                pts.append(p)
                cols.append(mix(c, c * .62 + V((0, .01, .07)), sh))
        # luz según la pendiente
        chunks = {}
        normals = [V((0, 1, 0))] * len(pts)
        for row in range(rows):
            for j in range(n):
                a = pts[max(row - 1, 0) * n + j]
                b = pts[min(row + 1, rows - 1) * n + j]
                c = pts[row * n + max(j - 1, 0)]
                d = pts[row * n + min(j + 1, n - 1)]
                nn = (b - a).cross(d - c)
                if nn.y < 0:
                    nn = -nn
                normals[row * n + j] = nn.normalized() if nn.length else V((0, 1, 0))
        for k, (nn, c) in enumerate(zip(normals, cols)):
            lit = max(0, (nn.dot(lib.SUN) + .25) / 1.25)
            light = mix(lib.BOUNCE_COL, lib.SKY_COL, nn.y * .5 + .5) + lib.SUN_COL * lit * .95
            cols[k] = V((min(1, c.x * light.x), min(1, c.y * light.y), min(1, c.z * light.z)))
        for row in range(rows - 1):
            g = chunks.setdefault(int(max(0, s0 + row * DS + 64) // CHUNK), {})
            for j in range(n - 1):
                a, b = row * n + j, row * n + j + 1
                quad = (a, a + n, b + n, b)
                p0, p1, p3 = pts[quad[0]], pts[quad[1]], pts[quad[3]]
                if (p1 - p0).cross(p3 - p0).y < 0:
                    quad = quad[::-1]
                g.setdefault("f", []).append(quad)
        out = []
        for key, g in sorted(chunks.items()):
            used = sorted({i for f in g["f"] for i in f})
            idx = {v: k for k, v in enumerate(used)}
            geo = Geo()
            geo.add([pts[i] for i in used], [tuple(idx[i] for i in f) for f in g["f"]], [cols[i] for i in used])
            out.append((f"suelo_{key}", geo))
        return out

    def extras(self):
        """Líneas de salida y meta, mar y lava."""
        out = []
        g = Geo()
        for s in (0.0, self.L):
            for a in range(26):
                for b in range(3):
                    x0, x1 = -13 + a, -12 + a
                    za, zb = s - 1.5 + b, s - .5 + b
                    q = [self.p.point(za, x0, .06), self.p.point(zb, x0, .06), self.p.point(zb, x1, .06),
                         self.p.point(za, x1, .06)]
                    if (q[1] - q[0]).cross(q[3] - q[0]).y < 0:
                        q = q[::-1]
                    g.add(q, [(0, 1, 2, 3)], lib.DARK if (a + b) % 2 else lib.SNOW)
        # borde de la pista: franjas rojas y blancas para que se vea hasta dónde llega
        red, s, k = lib.rgb(0xC8473A), -40.0, 0
        while s < self.L + 60:
            for side in (-1, 1):
                q = [self.ground(s, side * 12.3, .07), self.ground(s + DS, side * 12.3, .07),
                     self.ground(s + DS, side * 13.0, .07), self.ground(s, side * 13.0, .07)]
                if (q[1] - q[0]).cross(q[3] - q[0]).y < 0:
                    q = q[::-1]
                g.add(q, [(0, 1, 2, 3)], red if k % 2 else lib.SNOW)
            s += DS
            k += 1
        out.append(("lineas", g))
        for kind, on, lo, hi, level in (("mar", self.sea, 27, 150, -7.6), ("lava", self.lava, 21, 52, -7.4)):
            if not on:
                continue
            g = Geo()
            for side in (-1, 1):
                xs = [lo + (hi - lo) * i / 5 for i in range(6)]
                rows = int((self.L + 300) / 8) + 1
                verts, cols, faces = [], [], []
                for r in range(rows):
                    s = -64 + r * 8
                    for x in xs:
                        p = self.p.point(s, side * x, level)
                        t = fbm(s * .05, x * .09 * side)
                        verts.append(p)
                        if kind == "mar":
                            cols.append(mix(lib.rgb(0x1D86B8), lib.rgb(0x63CFE0), t + .4))
                        else:
                            cols.append(mix(lib.LAVA, lib.AMBER, t * 1.6) if t > 0 else mix(lib.LAVA, lib.rgb(0x6A1608), -t * 2))
                for r in range(rows - 1):
                    for j in range(len(xs) - 1):
                        a = r * len(xs) + j
                        q = (a, a + len(xs), a + len(xs) + 1, a + 1)
                        if (verts[q[1]] - verts[q[0]]).cross(verts[q[3]] - verts[q[0]]).y < 0:
                            q = q[::-1]
                        faces.append(q)
                g.add(verts, faces, cols)
            out.append((kind, g))
        return out


def build(t):
    lib.reset()
    tr = Track(t)
    tr.dress()
    for name, geo in tr.terrain() + tr.extras():
        lib.to_object(name, geo)
    os.makedirs(OUT, exist_ok=True)
    lib.export(os.path.join(OUT, f"pista_{t['id']}.glb"))
    with open(os.path.join(OUT, f"pista_{t['id']}.json"), "w") as fh:
        json.dump(tr.props, fh, separators=(",", ":"))
    print("pista", t["id"], {k: len(v) for k, v in tr.props.items() if len(v) > 40}, flush=True)


if __name__ == "__main__":
    only = [int(a) for a in sys.argv[1:]]
    for t in tracks():
        if not only or t["id"] in only:
            build(t)
