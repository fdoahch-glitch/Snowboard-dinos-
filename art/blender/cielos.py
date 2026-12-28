"""Cielos panorámicos (360°) del juego, renderizados con Blender -> assets/cielos/<nombre>.jpg

Cada cielo tiene degradado, nubes hechas con ruido, resplandor del sol en alto rango (HDR) y, de noche,
estrellas. El sol queda delante y a la izquierda, bajo, donde el juego dibuja los rayos de luz.
"""
import math
import os
import sys

import bpy

OUT = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "cielos")
SOL_AZ, SOL_EL = math.radians(-24), math.radians(9)  # respecto de "pista abajo"

# zenit, medio, horizonte, bajo (colores sRGB), nubes, color de nube, color del sol, fuerza, estrellas
CIELOS = {
    "day":    ((.04, .22, .62), (.22, .52, .90), (.76, .87, .98), (.60, .75, .90), .55, (1, 1, 1),        (1, .93, .75), 1.0, 0),
    "warm":   ((.08, .25, .62), (.34, .55, .86), (.95, .84, .74), (.70, .70, .84), .55, (1, .93, .86),    (1, .80, .50), 1.2, 0),
    "trop":   ((.02, .28, .66), (.16, .63, .88), (.76, .94, .96), (.45, .74, .86), .50, (1, 1, 1),        (1, .95, .78), 1.0, 0),
    "castle": ((.16, .12, .42), (.45, .34, .68), (.98, .66, .62), (.62, .50, .70), .60, (1, .74, .70),    (1, .55, .35), 1.4, 0),
    "ice":    ((.03, .24, .60), (.24, .56, .90), (.78, .90, 1.0), (.62, .80, .95), .35, (.96, .98, 1),    (.90, .96, 1), .9, 0),
    "night":  ((.01, .015, .06), (.03, .05, .15), (.14, .17, .34), (.08, .09, .19), .25, (.18, .22, .40), (.60, .72, 1), .5, 1),
    "space":  ((.008, .006, .05), (.04, .03, .16), (.25, .16, .45), (.10, .09, .24), .20, (.30, .22, .55), (.55, .65, 1), .4, 1),
}


def lineal(c):
    return tuple(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in c) + (1,)


def mundo(zenit, medio, horizonte, bajo, nubes, c_nube, c_sol, f_sol, estrellas):
    w = bpy.data.worlds.new("cielo")
    bpy.context.scene.world = w
    w.use_nodes = True
    nt = w.node_tree
    nt.nodes.clear()
    N = nt.nodes.new

    def mat(op, a, b=None):
        n = N("ShaderNodeMath")
        n.operation = op
        for k, v in enumerate((a, b)):
            if v is None:
                continue
            if isinstance(v, (int, float)):
                n.inputs[k].default_value = v
            else:
                nt.links.new(v, n.inputs[k])
        return n.outputs[0]

    def vec(op, a, b):
        n = N("ShaderNodeVectorMath")
        n.operation = op
        for k, v in enumerate((a, b)):
            if isinstance(v, tuple):
                n.inputs[k].default_value = v
            else:
                nt.links.new(v, n.inputs[k])
        return n.outputs["Value" if op == "DOT_PRODUCT" else "Vector"]

    def mezcla(f, a, b, modo="MIX"):
        n = N("ShaderNodeMix")
        n.data_type = "RGBA"
        n.blend_type = modo
        n.clamp_factor = True
        for k, v in ((0, f), (6, a), (7, b)):
            if isinstance(v, (int, float, tuple)):
                n.inputs[k].default_value = v
            else:
                nt.links.new(v, n.inputs[k])
        return n.outputs[2]

    def rango(v, a, b):
        n = N("ShaderNodeMapRange")
        n.interpolation_type = "SMOOTHSTEP"
        n.inputs[1].default_value, n.inputs[2].default_value = a, b
        nt.links.new(v, n.inputs[0])
        return n.outputs[0]

    d = N("ShaderNodeTexCoord").outputs["Generated"]
    xyz = N("ShaderNodeSeparateXYZ")
    nt.links.new(d, xyz.inputs[0])
    z = xyz.outputs["Z"]

    col = mezcla(rango(z, -.12, 0), lineal(bajo), lineal(horizonte))
    col = mezcla(rango(z, .0, .16), col, lineal(medio))
    col = mezcla(rango(z, .12, .75), col, lineal(zenit))

    # nubes: ruido estirado en horizontal, más densas cerca del horizonte
    ruido = N("ShaderNodeTexNoise")
    ruido.inputs["Scale"].default_value = 2.1
    ruido.inputs["Detail"].default_value = 9
    ruido.inputs["Roughness"].default_value = .62
    nt.links.new(vec("MULTIPLY", d, (1, 1, 3.0)), ruido.inputs["Vector"])
    borde = .60 - nubes * .18
    cubre = mat("MULTIPLY", rango(ruido.outputs["Fac"], borde, borde + .2),
                mat("MULTIPLY", rango(z, -.02, .07), mat("SUBTRACT", 1, rango(z, .35, .7))))
    sombra = mezcla(rango(ruido.outputs["Fac"], borde + .06, borde + .26), lineal(c_nube),
                    lineal(tuple(a * .55 + b * .45 for a, b in zip(c_nube, medio))))
    col = mezcla(mat("MULTIPLY", cubre, .9), col, sombra)

    # sol y resplandor
    sol = (math.sin(SOL_AZ) * math.cos(SOL_EL), math.cos(SOL_AZ) * math.cos(SOL_EL), math.sin(SOL_EL))
    cerca = mat("MAXIMUM", vec("DOT_PRODUCT", d, sol), 0)
    brillo = mat("ADD", mat("MULTIPLY", mat("POWER", cerca, 2500), 6 * f_sol),
                 mat("ADD", mat("MULTIPLY", mat("POWER", cerca, 120), .55 * f_sol),
                     mat("MULTIPLY", mat("POWER", cerca, 9), .16 * f_sol)))
    col = vec("ADD", col, vec("MULTIPLY", lineal(c_sol)[:3], brillo))

    if estrellas:
        vor = N("ShaderNodeTexVoronoi")
        vor.inputs["Scale"].default_value = 190
        nt.links.new(d, vor.inputs["Vector"])
        punto = mat("MULTIPLY", mat("SUBTRACT", 1, rango(vor.outputs["Distance"], .06, .13)), rango(z, .0, .1))
        col = vec("ADD", col, vec("MULTIPLY", (.9, .93, 1), punto))

    fondo = N("ShaderNodeBackground")
    salida = N("ShaderNodeOutputWorld")
    nt.links.new(col, fondo.inputs["Color"])
    nt.links.new(fondo.outputs[0], salida.inputs["Surface"])


def render(nombre, ancho=2048):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    mundo(*CIELOS[nombre])
    cam = bpy.data.cameras.new("c")
    cam.type = "PANO"
    cam.panorama_type = "EQUIRECTANGULAR"
    ob = bpy.data.objects.new("c", cam)
    sc.collection.objects.link(ob)
    ob.rotation_euler = (math.radians(90), 0, 0)  # mirando a +Y
    sc.camera = ob
    sc.render.engine = "CYCLES"
    sc.cycles.samples = 4
    sc.cycles.use_denoising = False
    sc.view_settings.view_transform = "Standard"
    sc.render.resolution_x, sc.render.resolution_y = ancho, ancho // 2
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 88
    sc.render.filepath = os.path.abspath(os.path.join(OUT, nombre + ".jpg"))
    bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for n in sys.argv[1:] or CIELOS:
        render(n)
