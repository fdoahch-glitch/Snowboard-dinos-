# Arte hecho en Blender

Todo lo que se ve en la pista sale de estos scripts. No se edita a mano: se cambia el script y se vuelve a generar.

| Script | Genera |
| --- | --- |
| `blender/kit.py` (piezas en `blender/props.py`) | `assets/models/kit.glb`: árboles, rocas, cercas, huesos, chozas, rampas, premios |
| `blender/tablas.py` | `assets/models/tablas.glb`: las 18 tablas |
| `blender/dinos.py` | `assets/models/dino_*.glb` y `jefe_*.glb`, con sus animaciones |
| `blender/pistas.py` | `assets/pistas/pista_N.glb` (terreno) y `pista_N.json` (dónde va cada pieza), las 15 pistas |

## Generar

Necesita Python 3.11 con `pip install bpy` (Blender como módulo):

```sh
python art/blender/kit.py
python art/blender/tablas.py
python art/blender/dinos.py
python art/blender/pistas.py        # o solo algunas: python art/blender/pistas.py 0 7
```

`pistas.py` lee la lista `TRACKS` de `juego.html`. La forma de la pista (`Path`) tiene que ser igual a la función `point` del juego: si cambia una, hay que cambiar la otra.

## Convenciones

- Se modela en coordenadas del juego (Y arriba, +Z hacia delante); `lib.py` convierte al exportar.
- La luz y las sombras del escenario van pintadas en los colores de los vértices y se dibujan sin luces, para que rinda en el teléfono.
- `fuente/` guarda los modelos originales de dinosaurios y jefes (tomados del repositorio Dino-run) que `dinos.py` vuelve a animar.

## Cielos

`python art/blender/cielos.py` genera `assets/cielos/*.jpg`: los siete cielos en 360°, con nubes, sol en alto rango y estrellas. No son fotos HDRI; se renderizan con Blender.
