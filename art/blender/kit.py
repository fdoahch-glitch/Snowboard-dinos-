"""Genera assets/models/kit.glb (todos los elementos, con la luz horneada).

Uso: python art/blender/kit.py [salida.glb]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib
import props

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "assets", "models", "kit.glb")

SIN_SUELO = {"moneda", "huevo_item", "huevo_ataque", "entrega", "ptero", "ptero2", "luna", "fantasma",
             "avalancha", "aro_fuego", "huevo_suelto"}
LEJOS = {"volcan", "volcan_lava", "monte1", "monte2", "torres"}

lib.reset()
for name, geo in props.catalog().items():
    far = name in LEJOS
    cols = lib.bake(geo, ao_dist=18 if far else 2.6, ao=0.45 if far else 0.6, shadow=True,
                    ground=None if (name in SIN_SUELO or far) else -0.3)
    lib.to_object(name, geo, cols, smooth=not far)
    print(name, len(geo.v), flush=True)
os.makedirs(os.path.dirname(out), exist_ok=True)
lib.export(out)
