# Mundos 3D de Snowboard Dinos

Los escenarios se modelan con Blender en GitHub Actions; no requiere instalar Blender en el teléfono ni en el PC.

- `mundo_01_cordillera.py`: crea desde cero un descenso abierto y serpenteante, con tres saltos, peraltes, túnel de hielo, bosque de pinos y laguna glaciar.
- `.github/workflows/blender-worlds.yml`: ejecuta Blender en modo background, exporta GLB, renderiza preview y valida los datos del recorrido.
- Entregables: `assets/models/raw/`, `assets/models/preview/` y `assets/tracks/`.

La integración con el HTML (selección de mundo, colisiones, física de salto, checkpoints y cámara) es una fase posterior obligatoria antes de reemplazar la pista activa.
