"""Prepara los dinosaurios y jefes para el juego -> assets/models/dino_*.glb y jefe_*.glb.

Parte de los modelos con esqueleto de art/fuente (vienen de Dino Run) y en Blender
les crea las animaciones de snowboard: Ride, Jump, Grab, Hurt y Cheer.
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Quaternion, Vector

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, "art", "fuente")
OUT = os.path.join(ROOT, "assets", "models")
X, Y, Z = Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))


def load(name):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=os.path.join(SRC, name))
    for o in list(bpy.data.objects):  # esfera de ayuda del importador
        if o.type == "MESH" and o.name.startswith("Icosphere"):
            bpy.data.objects.remove(o)
    arm = next((o for o in bpy.data.objects if o.type == "ARMATURE"), None)
    return arm


def min_z():
    dg = bpy.context.evaluated_depsgraph_get()
    low = 1e9
    for o in bpy.data.objects:
        if o.type != "MESH":
            continue
        ev = o.evaluated_get(dg)
        me = ev.to_mesh()
        co = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        m = np.array(ev.matrix_world, np.float32)
        low = min(low, float((co @ m[2, :3] + m[2, 3]).min()))
        ev.to_mesh_clear()
    return low


def clear_pose(arm):
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
        pb.rotation_quaternion = Quaternion()
        pb.location = (0, 0, 0)
        pb.scale = (1, 1, 1)


def turn(arm, bone, axis, ang):
    """Gira un hueso alrededor de un eje del modelo (X: lado, Y: hacia atrás, Z: arriba)."""
    pb = arm.pose.bones.get(bone)
    if pb is None:
        return
    local = (pb.bone.matrix_local.to_3x3().inverted() @ axis).normalized()
    pb.rotation_quaternion = pb.rotation_quaternion @ Quaternion(local, ang)


def lower(arm, dz):
    pb = arm.pose.bones["Hips"]
    pb.location = pb.location + pb.bone.matrix_local.to_3x3().inverted() @ Vector((0, 0, dz))


def pose(arm, p):
    """p: agacharse, cuello, cabeza, cola, brazos (abrirlos), lado, temblor."""
    names = {b.name for b in arm.pose.bones}
    biped = "L_Arm1" in names
    c = p.get("agacha", 0.5)
    for s, side in ((1, "L"), (-1, "R")):
        # patas traseras: muslo adelante, rodilla atrás
        turn(arm, f"{side}_Hind1", X, -0.55 * c)
        turn(arm, f"{side}_Hind2", X, 1.05 * c)
        turn(arm, f"{side}_Hind3", X, -0.55 * c)
        turn(arm, f"{side}_Hind1", Y, -s * 0.16 * c)  # abre las patas para equilibrarse
        if biped:
            open_ = p.get("brazos", 0.35)
            turn(arm, f"{side}_Arm1", Y, -s * 1.3 * open_)
            turn(arm, f"{side}_Arm1", X, p.get("adelante", -0.25))
            turn(arm, f"{side}_Arm2", X, -0.25)
        else:
            turn(arm, f"{side}_Front1", X, 0.45 * c)
            turn(arm, f"{side}_Front2", X, -0.95 * c)
            turn(arm, f"{side}_Front3", X, 0.5 * c)
            turn(arm, f"{side}_Front1", Y, -s * 0.2 * c)
    necks = [b for b in ("Neck1", "Neck2", "Neck3", "Neck4") if b in names]
    for b in necks:
        turn(arm, b, X, p.get("cuello", 0.0) / len(necks))
        turn(arm, b, Z, p.get("mira", 0.0) / len(necks))
    turn(arm, "Head", X, p.get("cabeza", 0.0))
    turn(arm, "Head", Y, p.get("ladea", 0.0))
    for i, b in enumerate(("Tail1", "Tail2", "Tail3", "Tail4", "Tail5")):
        turn(arm, b, X, p.get("cola", 0.1) * (1 if i else 1.6))
        turn(arm, b, Z, p.get("meneo", 0.0) * math.sin(p.get("fase", 0) - i * 0.9))


def action(arm, name, frames, fn):
    act = bpy.data.actions.new(name)
    arm.animation_data_create()
    arm.animation_data.action = act
    for f in range(0, frames + 1, 3):
        t = f / frames
        clear_pose(arm)
        bpy.context.view_layer.update()
        p = fn(t)
        pose(arm, p)
        bpy.context.view_layer.update()
        lower(arm, -min_z() + p.get("salto", 0.0))  # las patas quedan sobre la tabla
        for pb in arm.pose.bones:
            pb.keyframe_insert("rotation_quaternion", frame=f)
        arm.pose.bones["Hips"].keyframe_insert("location", frame=f)
    act.use_fake_user = True
    return act


def wave(t, k=1, ph=0):
    return math.sin(t * math.tau * k + ph)


ACTIONS = {
    "Idle": (60, lambda t: dict(agacha=0.04 + 0.04 * wave(t), cuello=0.06 * wave(t), mira=0.35 * wave(t, 1, 1),
                                meneo=0.12, fase=t * math.tau, brazos=0.1)),
    "Ride": (48, lambda t: dict(agacha=0.55 + 0.07 * wave(t, 2), cuello=0.12 + 0.05 * wave(t, 2, 1),
                                mira=0.12 * wave(t), cabeza=-0.08, cola=0.1, meneo=0.16, fase=t * math.tau,
                                brazos=0.4 + 0.1 * wave(t, 2))),
    "Jump": (30, lambda t: dict(agacha=0.95 - 0.25 * wave(t * .5), cuello=-0.2, cabeza=-0.15, cola=-0.12,
                                meneo=0.25, fase=t * math.tau, brazos=0.85, salto=0.0)),
    "Grab": (30, lambda t: dict(agacha=1.15, cuello=0.7, cabeza=0.25, cola=-0.2, meneo=0.3, fase=t * math.tau * 2,
                                brazos=0.15, adelante=-1.2)),
    "Hurt": (36, lambda t: dict(agacha=0.35 + 0.3 * abs(wave(t, 3)), cuello=0.2 * wave(t, 3), ladea=0.45 * wave(t, 2),
                                mira=0.6 * wave(t, 2, .7), cola=0.05, meneo=0.5, fase=t * math.tau * 3,
                                brazos=0.8 + 0.4 * wave(t, 4))),
    "Cheer": (36, lambda t: dict(agacha=0.15 + 0.35 * abs(wave(t, 2)), cuello=-0.45, cabeza=-0.2 + 0.2 * wave(t, 4),
                                 cola=-0.1, meneo=0.45, fase=t * math.tau * 2, brazos=1.25 + 0.25 * wave(t, 4),
                                 salto=0.12 * abs(wave(t, 2)))),
}


def tint(fn):
    """Recolorea las texturas de color base."""
    done = set()
    for m in bpy.data.materials:
        if not m.use_nodes:
            continue
        for n in m.node_tree.nodes:
            if n.type != "BSDF_PRINCIPLED":
                continue
            inp = n.inputs["Base Color"]
            node = inp.links[0].from_node if inp.is_linked else None
            while node is not None and node.type != "TEX_IMAGE":
                node = next((i.links[0].from_node for i in node.inputs if i.is_linked), None)
            if node is None:
                c = np.array(inp.default_value[:3], np.float32)[None]
                if not inp.is_linked:
                    inp.default_value = (*fn(c)[0], 1)
                continue
            img = node.image
            if img.name in done:
                continue
            done.add(img.name)
            px = np.empty(img.size[0] * img.size[1] * 4, np.float32)
            img.pixels.foreach_get(px)
            px = px.reshape(-1, 4)
            px[:, :3] = fn(px[:, :3])
            img.pixels.foreach_set(px.ravel())
            img.pack()


def lum(c):
    return (c @ np.array([0.3, 0.59, 0.11], np.float32))[:, None]


def shrink_images(size):
    for img in bpy.data.images:
        if img.size[0] > size:
            img.scale(size, size)
            img.pack()


def export(path):
    bpy.ops.export_scene.gltf(filepath=path, export_format="GLB", export_animations=True,
                              export_animation_mode="ACTIONS", export_image_format="WEBP", export_image_quality=88,
                              export_force_sampling=True, export_optimize_animation_size=True)


def dino(src, name):
    arm = load(src)
    for a in list(bpy.data.actions):
        bpy.data.actions.remove(a)
    for ad in [arm.animation_data]:
        if ad:
            for t in list(ad.nla_tracks):
                ad.nla_tracks.remove(t)
    for aname, (frames, fn) in ACTIONS.items():
        action(arm, aname, frames, fn)
    arm.animation_data.action = None
    clear_pose(arm)
    shrink_images(1024)
    export(os.path.join(OUT, f"dino_{name}.glb"))
    print("dino", name, flush=True)


def boss(src, name, keep, ratio, color):
    arm = load(src)
    for o in bpy.data.objects:
        if ratio < 1 and o.type == "MESH" and len(o.data.polygons) > 3000:
            bpy.context.view_layer.objects.active = o
            mod = o.modifiers.new("reduce", "DECIMATE")
            mod.ratio = ratio
            bpy.ops.object.modifier_move_to_index(modifier=mod.name, index=0)
            bpy.ops.object.modifier_apply(modifier=mod.name)
    for a in list(bpy.data.actions):
        base = a.name.split("|")[-1]
        if not any(base.startswith(k) for k in keep):
            bpy.data.actions.remove(a)
    if color:
        tint(color)
    shrink_images(1024)
    export(os.path.join(OUT, f"jefe_{name}.glb"))
    print("jefe", name, flush=True)


def ice(c):
    g = np.clip(lum(c) * 1.5 + 0.12, 0, 1)
    return np.clip(g * np.array([0.72, 0.9, 1.0]) + np.array([0.0, 0.03, 0.1]), 0, 1).astype(np.float32)


def raptor(c):
    g = lum(c)
    return np.clip(g * np.array([0.6, 0.95, 0.5]) + c * np.array([0.25, 0.05, 0.05]), 0, 1).astype(np.float32)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for src, name in (("n_arackar", "arackar"), ("n_ata", "atacamatitan"), ("n_chile", "chilesaurus"),
                      ("n_gonk", "gonkoken"), ("n_stego", "stegouros")):
        dino(src + ".glb", name)
    boss("golem_jefe.glb", "hielo", ("Quieto", "Gritar", "Golpe"), 0.5, ice)
    boss("trex.glb", "megaraptor", ("Correr", "Tomar", "Mandibula"), 1.0, raptor)
    boss("coloso_lava.glb", "volcan", ("Respirar", "Furia", "Golpe"), 0.3, None)
