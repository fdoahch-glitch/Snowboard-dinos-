"""Modelado común de Snowboard Dinos en Blender.

Todo se define en coordenadas del juego (Babylon: X lado, Y arriba, Z adelante) y
se convierte a Blender al crear cada objeto. La luz, las sombras y la oclusión se
hornean en los colores de vértice: el juego dibuja el escenario sin luces.
"""
import math
import random

import bpy  # debe ir antes que bmesh y mathutils
import bmesh
from mathutils import Matrix, Vector, noise
from mathutils.bvhtree import BVHTree

SUN = Vector((0.5, 0.8, -0.35)).normalized()  # hacia la luz
SUN_COL = Vector((0.55, 0.47, 0.33))
SKY_COL = Vector((0.66, 0.74, 0.90))
BOUNCE_COL = Vector((0.56, 0.58, 0.68))


def rgb(h):
    return Vector(((h >> 16 & 255) / 255, (h >> 8 & 255) / 255, (h & 255) / 255))


SNOW = rgb(0xF4F8FF)
SNOW_SH = rgb(0xC4D8F4)
BARK = rgb(0x7A5236)
BARK_D = rgb(0x553726)
PINE = rgb(0x2F6B4F)
PINE_D = rgb(0x1F4A41)
PINE_L = rgb(0x4C8C5A)
ROCK = rgb(0x7E8598)
ROCK_D = rgb(0x565C70)
ROCK_W = rgb(0x9A806A)
BONE = rgb(0xEFE3C6)
BONE_D = rgb(0xBFAE8A)
WOOD = rgb(0x9A6A3E)
WOOD_D = rgb(0x6B4528)
LEATHER = rgb(0x8A5A33)
ICE = rgb(0xA8E4FF)
ICE_D = rgb(0x5FB4E8)
AMBER = rgb(0xFFB21E)
AMBER_L = rgb(0xFFE08A)
RED = rgb(0xE5483B)
BLUE = rgb(0x2F86E6)
YELLOW = rgb(0xFFD23F)
GREEN = rgb(0x55B86A)
DARK = rgb(0x241C1A)
FIRE = rgb(0xFF8A1F)
LAVA = rgb(0xFF5418)


def mix(a, b, t):
    t = max(0.0, min(1.0, t))
    return a * (1 - t) + b * t


class Geo:
    """Malla en construcción: vértices, caras y un color por vértice."""

    def __init__(self):
        self.v, self.f, self.c, self.g = [], [], [], []  # g = 1 si emite luz propia

    def add(self, verts, faces, cols, glow=0):
        n = len(self.v)
        self.v += [Vector(p) for p in verts]
        if isinstance(cols, Vector):
            cols = [cols] * len(verts)
        self.c += [Vector(c) for c in cols]
        self.g += [glow] * len(verts)
        self.f += [tuple(i + n for i in f) for f in faces]

    def join(self, other, m=None):
        n = len(self.v)
        m = m or Matrix.Identity(4)
        self.v += [m @ p for p in other.v]
        self.c += other.c
        self.g += other.g
        flip = m.determinant() < 0
        self.f += [tuple(i + n for i in (f[::-1] if flip else f)) for f in other.f]
        return self

    # ---------- primitivas ----------
    def ball(self, pos, r, col, sc=(1, 1, 1), rough=0.0, sub=2, seed=0, glow=0, snow=None, rot=None):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1)
        bm.verts.ensure_lookup_table()
        verts, cols = [], []
        m = rot or Matrix.Identity(3)
        for v in bm.verts:
            d = v.co.normalized()
            k = 1 + rough * noise.noise(d * 1.7 + Vector((seed, seed * 2.3, 0)))
            k += rough * 0.5 * noise.noise(d * 4.1 + Vector((0, seed, 0)))
            p = m @ Vector((d.x * r * sc[0] * k, d.y * r * sc[1] * k, d.z * r * sc[2] * k))
            verts.append(Vector(pos) + p)
            c = col
            if snow is not None:
                up = (m @ d).y + noise.noise(d * 3 + Vector((seed, 0, 0))) * 0.25
                c = mix(col, SNOW, (up - snow) * 4)
            cols.append(c)
        faces = [[v.index for v in f.verts] for f in bm.faces]
        bm.free()
        self.add(verts, faces, cols, glow)

    def tube(self, path, radii, col, seg=8, cap=True, glow=0, cols=None):
        path = [Vector(p) for p in path]
        if not isinstance(radii, (list, tuple)):
            radii = [radii] * len(path)
        verts, cl, faces = [], [], []
        ref = Vector((0, 1, 0))
        first = (path[1] - path[0]).normalized()
        if abs(first.dot(ref)) > 0.92:
            ref = Vector((1, 0, 0))
        side = first.cross(ref).normalized()
        for i, p in enumerate(path):
            t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
            side = (side - t * side.dot(t)).normalized()
            up = side.cross(t).normalized()
            for j in range(seg):
                a = j / seg * math.tau
                verts.append(p + (side * math.cos(a) + up * math.sin(a)) * radii[i])
                cl.append(cols[i] if cols else col)
        for i in range(len(path) - 1):
            for j in range(seg):
                a, b = i * seg + j, i * seg + (j + 1) % seg
                faces.append((a, a + seg, b + seg, b))
        if cap:
            faces.append(tuple(range(seg)))
            faces.append(tuple(range((len(path) - 1) * seg + seg - 1, (len(path) - 1) * seg - 1, -1)))
        # asegura que las caras miren hacia fuera
        a, b, c = (verts[i] for i in faces[0][:3])
        out = a - path[0]
        if (b - a).cross(c - a).dot(out) < 0:
            faces[: (len(path) - 1) * seg] = [f[::-1] for f in faces[: (len(path) - 1) * seg]]
        if cap:
            for k, end, d in ((-2, path[0], path[0] - path[1]), (-1, path[-1], path[-1] - path[-2])):
                a, b, c = (verts[i] for i in faces[k][:3])
                if (b - a).cross(c - a).dot(d) < 0:
                    faces[k] = faces[k][::-1]
        self.add(verts, faces, cl, glow)

    def box(self, pos, size, col, bevel=0.0, rot=None, glow=0):
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1)
        for v in bm.verts:
            v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
        if bevel > 0:
            bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=2, affect="EDGES", profile=0.6)
        bm.verts.index_update()
        m = rot or Matrix.Identity(3)
        verts = [Vector(pos) + m @ v.co for v in bm.verts]
        faces = [[v.index for v in f.verts] for f in bm.faces]
        bm.free()
        self.add(verts, faces, col, glow)

    def poly(self, pts, col, glow=0):
        """Cara plana de doble lado (banderines, carteles, velas)."""
        n = len(pts)
        self.add(pts, [tuple(range(n))], col, glow)
        self.add(pts, [tuple(range(n))[::-1]], col, glow)


def rot(x=0, y=0, z=0):
    return Matrix.Rotation(y, 3, "Y") @ Matrix.Rotation(x, 3, "X") @ Matrix.Rotation(z, 3, "Z")


def xform(pos=(0, 0, 0), ry=0.0, s=1.0):
    return Matrix.Translation(pos) @ Matrix.Rotation(ry, 4, "Y") @ Matrix.Scale(s, 4)


def vertex_normals(geo):
    nor = [Vector() for _ in geo.v]
    for f in geo.f:
        a = geo.v[f[0]]
        for i in range(1, len(f) - 1):
            n = (geo.v[f[i]] - a).cross(geo.v[f[i + 1]] - a)
            for k in (f[0], f[i], f[i + 1]):
                nor[k] += n
    return [n.normalized() if n.length > 1e-9 else Vector((0, 1, 0)) for n in nor]


def bvh_of(geo):
    return BVHTree.FromPolygons(geo.v, geo.f, epsilon=1e-5) if geo.f else None


def _hemi(n, count):
    rnd = random.Random(7)
    out = []
    while len(out) < count:
        d = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)))
        if 0.1 < d.length <= 1:
            out.append(d.normalized())
    return out


_RAYS = _hemi(None, 40)


def bake(geo, ao_dist=3.0, ao=0.65, shadow=True, extra=None, ground=None, rays=20):
    """Convierte el color base en color iluminado (sol, cielo, sombra y oclusión)."""
    nor = vertex_normals(geo)
    trees = [t for t in (bvh_of(geo), extra) if t]
    out = []
    for p, n, c, g in zip(geo.v, nor, geo.c, geo.g):
        if g:
            out.append(c.copy())
            continue
        o = p + n * 0.04
        hit = tot = 0
        for d in _RAYS:
            if d.dot(n) < 0.15:
                continue
            tot += 1
            if ground is not None and d.y < -0.05 and (o.y - ground) / -d.y < ao_dist:
                hit += 1
            elif any(t.ray_cast(o, d, ao_dist)[0] for t in trees):
                hit += 1
            if tot >= rays:
                break
        occ = 1 - ao * (hit / tot if tot else 0)
        ndl = n.dot(SUN)
        lit = max(0.0, (ndl + 0.25) / 1.25)
        if shadow and lit > 0 and any(t.ray_cast(o + SUN * 0.06, SUN, 60)[0] for t in trees):
            lit *= 0.3
        amb = mix(BOUNCE_COL, SKY_COL, n.y * 0.5 + 0.5)
        light = amb * occ + SUN_COL * lit * (0.6 + 0.4 * occ)
        out.append(Vector((min(1, c.x * light.x), min(1, c.y * light.y), min(1, c.z * light.z))))
    return out


def to_bl(p):
    return (-p[0], -p[2], p[1])


def material():
    m = bpy.data.materials.get("horneado")
    if m:
        return m
    m = bpy.data.materials.new("horneado")
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 1
    att = nt.nodes.new("ShaderNodeVertexColor")
    att.layer_name = "Col"
    nt.links.new(att.outputs["Color"], bsdf.inputs["Base Color"])
    return m


def to_object(name, geo, cols=None, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([to_bl(p) for p in geo.v], [], [f[::-1] for f in geo.f])
    me.update()
    attr = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    for i, c in enumerate(cols or geo.c):
        attr.data[i].color = (c[0], c[1], c[2], 1)
    me.materials.append(material())
    for p in me.polygons:
        p.use_smooth = smooth
    me.set_sharp_from_angle(angle=math.radians(48))
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def export(path, **kw):
    opts = dict(filepath=path, export_format="GLB", export_yup=True, export_texcoords=False,
                export_normals=False, export_vertex_color="ACTIVE", export_all_vertex_colors=False,
                export_active_vertex_color_when_no_material=True, export_animations=False, export_apply=False)
    opts.update(kw)
    bpy.ops.export_scene.gltf(**opts)
