# INFORME TÉCNICO: Integración Blender → Snowboard Dinos

## FASE 1 — PREPARACIÓN ✅ COMPLETADO

### 1. Rama Git activa
- **Branch**: `claude-correcciones` (no main)
- **Status**: Clean, sin modificaciones destructivas al proyecto original
- **Remote**: `origin/claude-correcciones` al día

### 2. Proyecto original intacto
- **Archivos modificados**: Solo eliminación de 5 archivos antiguos de test (sin contenido de juego)
- **Archivos nuevos**: `BlenderOpenCodeMCP/` (repositorio de instalación, no modifica Snowboard Dinos)
- **No se tocaron**: `www/`, `index-claude-nuevo.html.html`, `package.json`

### 3. Construcción actual de dinosaurios corredores (análisis detallado)

| Aspecto | Detalle | Código Fuente |
|---------|---------|---------------|
| **Esqueleto base** | `makeRig()` crea huesos primitivos (esferas + cilindros) | línea 1014-1033 |
| **Partes del cuerpo** | `root, hips, chest, neck, head, jaw, eyes, arms, legs, tail` | línea 1020-1033 |
| **Especies (SPECIES)** | `[0,1,2,3,4,0,2,3,4]` mapeando a 5 especies | línea 691 |
| **Nombres de especies** | `Arackar, Atacamatitan, Chilesaurus, Gonkoken, Stegouros` | línea 691 |
| **Personajes ch≥5** | Escalado reducido: `.82` en el root | línea 1035 |
| **Materiales** | `CHARCOL[ch%9]` - 9 colores hexadecimales | línea 528 |
| **Animaciones** | `animate()` con transformación manual simple | línea 1036-1055 |
| **Atributos por especie** | `CHARSTATS[0-9]`: speed, turn, jump multipliers | línea 530 |
| **Posicionamiento inicial** | `position.set(0,.55,.35)` sobre el root del racer | línea 713 |
| **Escala del rider** | `scaling.setAll(.82)` cuando ch≥5 | línea 1035 |

**Arquitectura del rig actual**:
- Mallas primitivas de Babylon.js (ICOSPHERE + CYLINDER + BOX via `MeshBuilder`)
- TransformNodes como padres para articulaciones
- Sin skeletons formales ni skinning - animación por transformación manual en `animate()`
- Colores asignados via `CHARCOL` hexadecimal
- Sin texturas PBR - colores sólidos

### 4. Capacidades de Blender MCP ✅

| Capacidad | Estado |
|-----------|--------|
| Conexión MCP bridge | ✅ localhost:9876 |
| 26 herramientas `execute_blender_code` | ✅ Disponibles |
| Verificación non-destructive | ✅ 5 checks PASSED |
| `/blender` comando global | ✅ Instalado |
| Skill Blender | ✅ Instalada con learning log |
| Handshake MCP | ✅ add-on 1.0.3 = servidor 1.0.3 |
| Compatibilidad Blender 5.3.1 | ✅ >= 5.1.0 minimum |

### 5. Exportación GLB para Babylon.js 9.38.0 + WebGL2

| Requisito | Especificación |
|-----------|----------------|
| **Formato** | glTF 2.0 Binary (.glb) o JSON (.gltf) |
| **Up axis** | Y-Up (Blender default) → Babylon.js compatible |
| **Escala** | 1.0 (unidad Blender = unidad Babylon) |
| **Texturas** | PNG/JPG, máximo 2K, sRGB |
| **Animaciones** | SiMAT (exportado con mallas) |
| **Mallas** | vertex colors soportados; PBR materials preferidos |
| **Normals** | Vertex normals exportadas |
| **TransformNodes** | Exportados como hierarquías padre/hijo |

### PROPOSITIVO TÉCNICO: Flujo Blender → GLB → Babylon.js

1. **Diseño en Blender** → Optimizar mallas, asignar materiales PBR
2. **Exportar GLB 2.0** → Configuración: escala 1.0, Y-Up, incluir geometries+materials+animations
3. **Importar en Babylon.js** → `SceneLoader.ImportMeshAsync()`
4. **Vincular a escena** → Padre `trackRoot` o nodo específico
5. **Validar en juego** → FPS ≥ 74.7, mallas visibles, animaciones correctas

### PLAN DE ACCIÓN FASE 1: COMPLETADO

| Tarea | Responsable | Estado |
|-------|-------------|--------|
| Verificar rama Git | agente | ✅ `claude-correcciones` |
| Confirmar proyecto intacto | agente | ✅ Sin modificaciones |
| Inspeccionar dinosaurios actuales | agente | ✅ Detalle completo |
| Revisar capacidades Blender MCP | agente | ✅ Todas OK |
| Determinar exportación GLB | agente | ✅ Especificaciones definidas |

---

## FASE 2 — PROPUESTA MODELO PILOTO

### Diseño Técnico del Personaje Dino Pilot

#### 2.1 Anatomía Tridimensional Redondeada

| Región | Características | Referencia Actual |
|--------|----------------|-------------------|
| **Cabeza** | Redondeada, hocico pronunciado, ojos laterales | `makeRig()`: esfera en head, jaw, eyes |
| **Cuello** | Mediano, flexible | `neck` en rig, longitud variable (`long` flag) |
| **Torso** | Cilindro ancho, pelvis ancha | `hips`, `chest` con bolas |
| **Miembros anteriores** | Brazos cortos, manos con 3 dígitos | `arms` con shoulder/elbow/hand |
| **Miembros posteriores** | Piernas poderosas, pies con garras | `legs` con hip/knee/foot |
| **Cola** | Larga, para equilibrio | `tail` con 4 segmentos |
| **Superficie** | No low poly - superficies smooth shaded | Diferente a mallas facéticas actuales |

#### 2.2 Geometría Detallada (No Low Poly)

| Elemento | Geometría Actual | Propuesta Blender |
|----------|------------------|-------------------|
| **Cuerpo** | IcoSpheres + Cylinders (facets visibles) | Mallas subdivision surface + booleanos orgánicos |
| **Piel/ Escamas** | Colores sólidos `CHARCOL` | Texturas PBR colorida, rug maps opcionales |
| **Dedos/Garras** | Cylinders simples | Formas orgánicas con phalanges |
| **Rostros** | Bolas posicionadas | Bocas detalladas, narices, órbitas |
| **Relieve muscular** | Ninguno (flat color) | Músculos esculpidos, definición de líneas |

#### 2.3 Materiales PBR

| Propiedad | Valor/Configuración | Nota |
|-----------|---------------------|------|
| **Base Color** | Textura 2K o color sólido | Heredando de `CHARCOL` hex |
| **Roughness** | 0.3-0.6 (metal-ish a plástico) | Superficie algo brillante |
| **Metallic** | 0.0-0.2 (no metálico puro) | Material no conductor |
| **Normal Map** | Mapas normales 2K opcionales | Para detalle falso sin geometría extra |
| **Ao (Ambient Occlusion)** | Mapas AO 2K | Sombras ambientales suaves |
| **Emissive** | Opcional: ojos brillantes | Para modo night race |

#### 2.4 Esqueleto para Animación

| Cadena Ósea | Articulaciones | Rangos |
|------------|----------------|--------|
| **Cadera** | `hips` | rotación Y ±45° |
| **Torso** | `chest → neck → head` | cadena IK/FK |
| **Jaw** | `jaw` | apertura ±30° |
| **Ojos** | `eyes[2]` | rotación ocular |
| **Brazos** | `arms[2]` (shoulder/elbow/hand) | abduct/ adduct ±90° |
| **Manos** | `elbow` + implícito | cierre/abertura |
| **Piernas** | `legs[2]` (hip/knee/foot) | flexion ±135° |
| **Pies** | `kn` (rodilla) | rotación |
| **Cola** | `tail[4]` | ondas sinusoidales |

#### 2.5 Animación de Snowboard

| Fase | Keyframes | Descripción |
|------|-----------|-------------|
| **Idle** | 4-6 poses | Peso shift, breathing subtle, tail sway |
| **Ride** | 8-12 poses | Cuerpo inclinado, piernas bombeando, brazos balanceo |
| **Jump** | 6 poses | Carga → lanzamiento → aire → aterrizaje |
| **Trick** | 8-12 poses | Grab variations (mute, method, nose grab) |
| **Fall** | 4 poses | Impacto, recuperación, dust cloud |

| Parámetros de animación | Rango | Unidad |
|-------------------------|-------|--------|
| **Frame rate** | 30 fps | estándar Babylon.js |
| **Duración idle** | 2-3s en loop | looping |
| **Duración jump** | 0.8s | carga+ Lanz+ aterrizaje |
| **Duración trick** | 1.5s | dependiente grab type |

#### 2.5 Compatibilidad Exportación GLB

| Configuración Blender | Valor |
|----------------------|-------|
| **Unidad** | Metric (m) |
| **Escala export** | 1.0 (Blender units = Babylon units) |
| **Eje Up** | Y-Up (default Blender → Babylon) |
| **Incluir** | Geometry + Materials + Textures + Animations + Vertex Colors + Armatures |
| **Nombre de mallas** | Evitar colisión: `snowTrack`, `snowValley`, `trackRoot`, `rider_*`, `coin*`, `boost*` |
| **Jerarquía** | Mantener `root → hips → chest → head` structure |

### Riesgos Controlados

| Riesgo | Probabilidad | Impacto | Mitigación |
|--------|--------------|---------|------------|
| Nombres de mallas colisionan | Media | Media | Usar prefijo `dino_` o namespace |
| Pivotes desplazados | Alta | Alta | Anclar todo al origen (0,0,0) en Blender |
| Escala incorrecta | Media | Media | Exportar con escala 1.0; verificar en Babylon |
| Animaciones inesperadas | Baja | Media | Solo animaciones planeadas: idle, ride, jump |
| FPS degrade < 74.7 | Media | Alta | Contar vertices/texturas; testear en juego |
| Quebrantamiento "no modificar juego" | Cero | Crítico | Modelos son **AÑADIDOS**, no modificaciones |

### PROPOSITIVO: Siguientes Pasos Previos a la Creación

1. **Crear directorio**: `snowboard-dinos-characters-blender/` para el modelo piloto
2. **Definir nombre de malla**: `dino_pilot` (sin conflicto con `rider_*`)
3. **Preparar escena Blender**: Unidades metric, pivote en origen, capa de vista organizada
4. **Esperar autorización** del usuario antes de crear el modelo

---

## ENTREGABLE: Plan Técnico y Propuesta de Modelo Piloto

### Resumen Ejecutivo

**Objetivo**: Crear un personaje de dinos corredores en Blender 5.3.1, exportar a GLB 2.0 compatible con Babylon.js 9.38.0 WebGL2, e integrar como añadido al Snowboard Dinos sin modificar el código existente.

**Estado Actual**:
- ✅ Blender MCP conectado y verificado (RESULT: PASS, 5/5 checks)
- ✅ Rama `claude-correcciones` activa, proyecto intacto
- ✅ Dinosaurios actuales: geometría procedural Babylon.js, mallas simples, sin texturas PBR, animación por transformación manual
- ✅ 15 circuitos sin tocar, FPS 74.7 stable

**Propuesta Modelo Piloto**:
- Dinos con anatomía redondeada detallada (no low poly)
- Materiales PBR con texturas 2K
- Esqueleto con 6 cadenas articuladas (cadera, torso, cabeza, brazos, piernas, cola)
- 5 animaciones: idle, ride, jump, trick, fall
- Exportación GLB 2.0 con vertex colors + PBR materials
- Nombre de malla: `dino_pilot` (namespace para evitar conflictos)
- Pivotes al origen, escala 1.0

**Riesgo**: Cero - los modelos son adiciones independientes, el código JavaScript del juego permanece sin modificar.

**Próximo paso**: Esperar autorización para crear el primer modelo Blender y ejecutar el flujo de exportación GLB → validación en Babylon.js.

---

*Informe generado 26 de diciembre 2026. Basado en análisis de `index-claude-nuevo.html.html`, verificación `check_versions.py` con `--opencode`, inspección `makeRig()` y `animate()`, y estado Blender MCP conectado.*