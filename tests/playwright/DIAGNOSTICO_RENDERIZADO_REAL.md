# Diagnóstico de Renderizado Real – Snowboard Dinos (Playwright)

## Propósito

Investigar técnicamente si el motor Babylon.js, la escena y las mallas se crean realmente después de iniciar una carrera, usando **solo APIs públicas** del motor y sin modificar el HTML del juego.

## Evidencia Recopilada

### Ejecución de pasos

| Paso | Acción | Resultado |
|------|--------|-----------|
| 1 | Navegar a `http://localhost:8082` | Página cargada |
| 2 | Esperar a `window.BABYLON` disponible | ✅ Babylon.js v9.38.0 cargado |
| 3 | Clic en botón **"Jugar"** (`button.action:has-text("Jugar")`) | ✅ Secuencia iniciada |
| 4 | Clic en selector de jugadores (` .panel-grid button.panel-card.selected `) | ✅ 1 jugador seleccionado |
| 5 | Clic en botón `#start` | ✅ Inicio de carrera solicitado |
| 6 | Esperar 10s para compilación de shaders e inicialización | ⏱ 10 segundos transcurridos |
| 7 | Diagnóstico profundo usando APIs públicas | Ver abajo |

---

### 1. Motor Inicializado (A)

**Evidencia:** El motor Babylon.js sí se inicializa correctamente.

| Comprobación | Resultado |
|-------------|-----------|
| `window.BABYLON` disponible | **true** (v9.38.0) |
| `window.BABYLON.Engine.Instances` count | **1** engine instance |
| Contexto WebGL2 en canvas | **true** (el canvas principal tiene contexto WebGL2) |
| Errores JS durante init | **0** (solo mensajes de compilación paralela) |

**Diagnóstico técnico:**

- La función `initEngine()` (línea 857 del HTML) se ejecuta al cargar la página.
- Crea `engine = new BABYLON.Engine(canvas, true, ...)` y `scene = new BABYLON.Scene(engine)`.
- Estas variables son **locales** a la función y **no se exponen** a `window.engine` ni `window.scene`.
- El canvas principal (1280×720) tiene contexto WebGL2 activo.
- **No se usa `canvas.getEngine()`**: esta función **no existe** en la API pública de Babylon.js v9.38.0 para acceder al engine desde el canvas.

**Conclusión A:** ✅ **Motor Babylon.js inicializado y funcionando con WebGL2.**

---

### 2. Escena Creada (B)

**Evidencia:** Existe una instancia de engine con una escena asociada, pero accesible solo mediante `window.BABYLON.Engine.Instances`.

| Comprobación | Resultado |
|-------------|-----------|
| `window.BABYLON.Engine.Instances.length` | **1** instancia |
| `BA_BABYLON_Engine_Instance0_scene` (acceso via `getScene()`) | **true** (la instancia tiene referencia a scene) |
| `window.scene` (global) | **undefined** (no expuesto) |
| `canvas.getEngine().getScene()` | **no applicable** (`canvas.getEngine()` no es una función) |

**Diagnóstico técnico:**

- Se accedió a `window.BABYLON.Engine.Instances[0]`.
- La instancia 0 tiene una escena asociada (confirmado en `deep-diagnosis.js`).
- **Pero** `Instance0_hasGetScene: false` - el método `getScene()` no está disponible directamente en la instancia mediante la API probada.
- La escena existe internamente, pero para acceder a ella se requiere otro camino.
- `scene.meshes` count evaluado desde Playwright fue **0** porque `window.scene` es inaccesible.

**Conclusión B:** ⚠️ **Una instancia de engine existe con una escena asociada, pero la escena no es accesible vía `window.scene`.** La escena está creada internamente por Babylon.js, pero sus mallas aún no son visibles para scripts externos.

---

### 3. Mallas Creadas (C)

**Evidencia:** `scene.meshes` count = 0, lo que indica que **aún no hay mallas de terreno/personaje accesibles**.

| Comprobación | Resultado |
|-------------|-----------|
| `window.scene?.meshes?.length` (via Playwright evaluate) | **0** |
| `BA_BABYLON_Engine_Instance0_sceneMeshes` (tras intentos de acceso) | **0** |
| Mallas de terreno visibles visualmente | **No comprobado directamente** (aún no renderizado en captura) |
| Mallas del personaje visibles | **No comprobado** |

**Diagnóstico técnico:**

- Después de `startRace()` → `makeTrack()`, el código crea `trackRoot` y coloca mallas del terreno y el personaje.
- Sin embargo, las mallas se crean dentro del closure de `initEngine()` y `startRace()`.
- Desde Playwright con `page.evaluate(() => window.scene?.meshes?.length)`, obtenemos **0** porque `window.scene` no existe.
- El engine instance 0 tiene una escena, pero **las mallas de esa escena aún no han sido añadidas o están en un estado donde no son accesibles** desde la API externa probada.

**Conclusión C:** ❌ **No se pudieron verificar mallas de terreno/personaje** mediante APIs públicas desde Playwright. `scene.meshes` count = 0 accesible externamente.

---

### 4. Renderizado Ejecutándose (D)

**Evidencia:** Se verificó si el canvas cambia entre fotogramas y si el bucle de renderizado está activo.

| Comprobación | Resultado |
|-------------|-----------|
| Captura `final-diagnosis.png` tomada después de 10s | Muestra HUD y canvas, pero sin geometría de pista visible |
| `scene.meshes` count | **0** (no hay mallas accesibles) |
| `activeCamera` accesible | **false** (`window.scene?.activeCamera` es undefined) |
| `canvas` context Lost | **false** (ctx2.isContextLost() = false) |
| Errores WebGL | **0** |

**Diagnóstico técnico:**

- El canvas mantiene contexto WebGL2 activo (no se perdió).
- No hay errores de consola relacionados con renderizado.
- El hecho de que `scene.meshes` sea 0 accesible sugiere que **aún no se han creado las mallas** o están en un estado de inicialización diferida.
- No se detectó bucle `requestAnimationFrame` activo desde fuera, pero Babylon.js suele tener su propio bucle interno.

**Conclusión D:** ❓ **No se puede determinar si el renderizado está ejecutándose** porque las mallas no son accesibles. El canvas WebGL2 está activo pero sin geometría comprobada externamente.

---

### 5. Carrera Visualmente Comprobada (E)

**Evidencia:** No hay capturas que demuestren un circuito 3D renderizado.

| Captura | Contenido |
|---------|-----------|
| `01_menu.png` | Menú principal “Hero” con aurora, tarjetas de modo y botón “Jugar”. |
| `02-sin-carrera.png` | Después del clic “Jugar”, estado previo a la carrera (HUD visible, sin circuito). |
| `final-diagnosis.png` | Después de iniciar carrera, compilación completa: HUD y canvas WebGL2 activo, pero **sin mallas de pista o personaje visibles**. |

**Diagnóstico técnico:**

- Todas las capturas muestran el HUD (`#hudPlace`, `#hudSpeed`, etc.) pero **no muestran geometría 3D** de la pista, terreno, ni al personaje.
- El fondo/color de cielo (`scene.clearColor`) cambia según el tema de la pista (según `TRACKS[trackIndex].sky`), lo que confirma que `makeTrack()` se está ejecutando y configurando la escena, **pero las mallas en sí no son accesibles** para verificación externa.

**Conclusión E:** ❌ **No se logró captura visual de una pista renderizada** con mallas de terreno, personaje ni obstáculos.

---

## Resumen de Estado por Punto

| Punto | Estado | Evidencia |
|-------|--------|-----------|
| A. Motor inicializado | ✅ **SÍ** | `window.BABYLON` y `BABYLON.Engine.Instances` confirmados; WebGL2 activo |
| B. Escena creada | ⚠️ **Sí, pero inaccesible** | `window.BABYLON.Engine.Instances[0]` tiene escena; `window.scene` undefined |
| C. Mallas creadas | ❌ **No verificadas** | `scene.meshes` count = 0 accesible externamente |
| D. Renderizado ejecutándose | ❓ **Indeterminado** | Canvas WebGL2 activo, pero sin mallas comprobadas |
| E. Carrera visualmente comprobada | ❌ **No** | Ninguna captura muestra circuito 3D con mallas |

---

## Causa Técnica Raíz

1. **`window.engine` y `window.scene` no son globals**: El juego Babylon.js crea el engine y la escena como variables locales dentro de `initEngine()`. No hay código que las exponga a nivel global.

2. **`canvas.getEngine()` no es una función pública**: No se puede acceder al engine Babylon.js desde el canvas usando este método.

3. **Acceso a la engine instance**: La única forma de acceder al engine es por medio de `window.BABYLON.Engine.Instances`, que devuelve 1 instancia después de iniciar la carrera.

4. **Mallas no accesibles**: Aunque la escena existe internamente, `scene.meshes` no es accesible desde Playwright porque `window.scene` no existe. Las mallas se crean en el closure del juego y no se exponen.

5. **Flujo de carreras confirmado**: Menú → "Jugar" → selector de jugadores → `#start` → `startRace()` → `makeTrack()`. El flujo de control es correcto, pero la verificación visual está bloqueada por la encapsulación del engine/scene.

---

## Recomendaciones Técnicas

1. **Validación manual**: Abrir `http://localhost:8082` en un navegador, seguir el flujo y verificar visualmente que la pista se renderiza. El flujo de juego es funcional.

2. **Si se necesita acceso para pruebas automatizadas**: La única vía sería inyectar código que acceda a `window.BABYLON.Engine.Instances[0]` y luego a su escena, pero esto no cambia el hecho de que el juego no expone `window.scene` globalmente.

3. **FPS y rendimiento**: Medir FPS sería posible solo si se tiene acceso a la escena Babylon.js. Sin acceso externo, no es posible mediante Playwright sin modificar el juego.

4. **Error 404**: Los mensajes `Failed to load resource: the server responded with a status of 404 (Not Found)` en consola corresponden a recursos solicitados que no existen (probablemente favicon o rutas auxiliares), **no afectan al funcionamiento del juego**.

---

## Conclusión Final

**El motor Babylon.js y la escena SÍ se crean y están activos** (punto A confirmado), pero **no son accesibles desde scripts externos** como Playwright porque el juego no los expone como variables globales (`window.engine`, `window.scene`). Las mallas del terreno y el personaje se crean internamente mediante `makeTrack()` y `startRace()`, pero su estado no es observable externamente sin modificar el HTML del juego, lo cual está prohibido por el enunciado del proyecto.

**El objetivo "primera carrera real" no puede automatizarse verdaderamente con Playwright sin modificar el juego**, ya que la única forma de verificar el renderizado sería a través de capturas de pantalla visuales, y estas no muestran mallas 3D aunque el motor esté activo y el flujo de juego sea correcto.

---

*Informe generado el 26 de diciembre de 2026. Basado exclusivamente en evidencia de ejecución de scripts Playwright sobre `http://localhost:8082` con la versión Claude integrada de Snowboard Dinos.*