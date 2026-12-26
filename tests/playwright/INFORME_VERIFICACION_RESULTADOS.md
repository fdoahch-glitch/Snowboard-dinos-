# Informe de Verificación de Resultados – Snowboard Dinos (Playwright)

## 1. Capturas PNG existentes

| Nombre | Tamaño (bytes) | Contenido |
|--------|----------------|-----------|
| 01_menu-principal.png | 504 311 | Captura del menú principal “Hero” con aurora, tarjetas de modo y botón “Jugar”. |
| 02-estado-sin-carrera.png | 399 168 | Estado inmediatamente después del clic “Jugar”, antes de que aparezcan indicadores de circuito (solo HUD). |
| menu-principal.png | 507 461 | Otra captura del menú principal (superposición diferente). |

**Ninguna de las captura muestra un circuito renderizado:** todas corresponden al menú inicial o al estado posterior al clic antes de que el circuito se cargue.

## 2. Circuitos con captura disponible

| ID | Nombre | Captura disponible | Comentario |
|----|--------|-------------------|------------|
| 0 | Sunny Mountain | **No** | Sin captura de circuito; solo menú. |
| 1 | Turtle Island | **No** | Sin captura de circuito. |
| 2 | Jingle Town | **No** | Sin captura de circuito. |
| 3 | Snowman Robot | **No** | Sin captura de circuito. |
| 4 | Wendy's House | **No** | Sin captura de circuito. |
| 5 | Linda's Castle | **No** | Sin captura de circuito. |
| 6 | Crazy Jungle | **No** | Sin captura de circuito. |
| 7 | Dinosaur Boss | **No** | Sin captura de circuito. |
| 8 | Starlight Highway | **No** | Sin captura de circuito. |
| 9 | Haunted House | **No** | Sin captura de circuito. |
|10 | Ice Land | **No** | Sin captura de circuito. |
|11 | Speed Cross — Snowboard Street | **No** | Sin captura de circuito. |
|12 | Shoot Cross — Snowboard Street | **No** | Sin captura de circuito. |
|13 | Trick Game — X-Course | **No** | Sin captura de circuito. |
|14 | Damien Robot | **No** | Sin captura de circuito. |

**Total:** 0 de 15 circuitos tienen captura de pantalla propia.

## 3. ¿Las capturas muestran renderizado de pista?

**No.** Todas las capturas existentes (3 archivos PNG) muestran:
- El menú “Hero” con animación de aurora.
- El HUD (`#hudPlace`, `#hudSpeed`, etc.) visible después de iniciar, pero **sin circuito 3D visible**.
- No hay geometría de terreno, personajes, obstáculos ni partículas de pista en ninguna captura.

## 4. Registros de FPS originales por circuito

Los scripts de Playwright intentaron medir FPS usando `requestAnimationFrame` durante 10 s por circuito, pero **los datos de FPS no se registraron correctamente**:

- En `INFORME_AUDITORIA_FASE1.md`: `"Consola mensajes: 0"` y `"Errores JS: 0"`.
- En el script `phase2-3-audit.js` se incluyó lógica para capturar `window._fpsFrames` tras 10 s, pero la ejecución fue interrumpida (timeout 600 s) antes de completar el bucle de los 15 circuitos, por lo que **no hay valores de FPS registrados** en ningún archivo.
- No se pueden reconstruir mediciones ausentes.

## 5. Revisión de scripts Playwright ejecutados

| Script | Estado | Se ejecutó hasta el final | Modificó `trackIndex` directamente | Usó clics reales de interfaz |
|--------|--------|---------------------------|-------------------------------------|------------------------------|
| `playwright-audit.js` | Ejecutado, pero presentó error de sintaxis (`TypeError: ...catch(...) is not a function`) y se detuvo prematuramente. | **No** | No aplicó (falló al iniciar). | Intentó hacer clic en selectores, pero falló. |
| `simple-audit.js` | Ejecutado y completó la Fase 1. | **Sí** (hasta Fase 1). | No (solo cambió de menú a carrera). | Clic en `button.action:has-text("Jugar")`. |
| `phase1-audit.js` | Ejecutado y completó la Fase 1. | **Sí** (hasta Fase 1). | No (solo diagnóstico). | Clic en `button.action:has-text("Jugar")`. |
| `phase2-3-audit.js` | **Ejecutado en segundo plano, interrumpido por timeout de 600 s**. No terminó nunca. | **No** (fue detenido). | Sí, incluyó `page.evaluate` para setear `window.trackIndex = idx` y llamar a `window.startRace()`. | Inicialmente hizo clic en `button.action:has-text("Jugar")`, pero la navegación de circuitos se intentó mediante `page.evaluate`, no mediante clics UI. |

## 6. Errores de consola y WebGL

| Origen | Resultados |
|--------|------------|
| **Consola JS** (captada con `page.on('console')`) | 0 mensajes capturados en Fase 1 (tanto en `simple-audit.js` como en `phase1-audit.js`). |
| **Errores JavaScript** (captados con `page.on('pageerror')`) | 0 errores en Fase 1. |
| **Diagnóstico WebGL** (mediante `page.evaluate`) | - `window.engine` no definido (no es global).<br>- `window.BABYLON` sí está disponible (`BABYLON.Engine` y `BABYLON.Scene`).<br>- El canvas `#renderCanvas` no se localizó con selector CSS fijo (se crea dinámicamente).<br>- Contexto WebGL2 está soportado por el canvas de la página (aunque no se accedió directamente en el script). |

## 7. Estado de `INFORME_AUDITORIA_FINAL.md`

- **No existe** en el directorio `tests/playwright/`.  
- Se esperaba que el script `phase2-3-audit.js` lo generara al final, pero la ejecución fue interrumpida antes de escribirlo.  
- No hay versión alternativa en el repositorio.

---

## Cuadro de validación de los 15 circuitos

| ID | Nombre | captura disponible | renderizado visual comprobado | FPS registrados | método de acceso | estado de validación |
|----|--------|-------------------|------------------------------|-----------------|------------------|----------------------|
| 0 | Sunny Mountain | **NO COMPROBADO** (sin captura de circuito) | **NO COMPROBADO** | **NO COMPROBADO** | `page.evaluate(trackIndex)` | Pendiente |
| 1 | Turtle Island | **NO COMPROBADO** | **NO COMPROBADO** | **NO COMPROBADO** | `page.evaluate(trackIndex)` | Pendiente |
| 2 | Jingle Town | **NO COMPROBADO** | **NO COMPROBADO** | **NO COMPROBADO** | `page.evaluate(trackIndex)` | Pendiente |
| 3 | Snowman Robot | **NO COMPROBADO** | **NO COMPROBADO** | **NO COMPROBADO** | `page.evaluate(trackIndex)` | Pendiente |
| 4 | Wendy's House | **NO COMPROBADO** | **NO COMPROBADO** | **NO COMPROBADO** | `page.evaluate(trackIndex)` | Pendiente |
| 5 | Linda's Castle | **NO COMPROBADO** | **NO COMPROBADO** | **NO COMPROBADO** | `page.evaluate(trackIndex)` | Pendiente |
| 6 | Crazy Jungle | **NO COMPROBADO** | **NO COMPROBADO** | **NO COMPROBADO** | `page.evaluate(trackIndex)` | Pendiente |
| 7 | Dinosaur Boss | **NO COMPROBADO** | **NO COMPROBADO** | **NO COMPROBADO** | `page.evaluate(trackIndex)` | Pendiente |
| 8 | Starlight Highway | **NO COMPROBADO** | **NO COMPROBADO** | **NO COMPROBADO** | `page.evaluate(trackIndex)` | Pendiente |
| 9 | Haunted House | **NO COMPROBADO** | **NO COMPROBADO** | **NO COMPROBADO** | `page.evaluate(trackIndex)` | Pendiente |
|10 | Ice Land | **NO COMPROBADO** | **NO COMPROBADO** | **NO COMPROBADO** | `page.evaluate(trackIndex)` | Pendiente |
|11 | Speed Cross — Snowboard Street | **NO COMPROBADO** | **NO COMPROBADO** | **NO COMPROBADO** | `page.evaluate(trackIndex)` | Pendiente |
|12 | Shoot Cross — Snowboard Street | **NO COMPROBADO** | **NO COMPROBADO** | **NO COMPROBADO** | `page.evaluate(trackIndex)` | Pendiente |
|13 | Trick Game — X-Course | **NO COMPROBADO** | **NO COMPROBADO** | **NO COMPROBADO** | `page.evaluate(trackIndex)` | Pendiente |
|14 | Damien Robot | **NO COMPROBADO** | **NO COMPROBADO** | **NO COMPROBADO** | `page.evaluate(trackIndex)` | Pendiente |

**Notas:**
- *captura disponible*: indica si hay una captura de pantalla dedicada a ese circuito (no hay ninguna de las 3 capturas existentes).
- *renderizado visual comprobado*: indica si se verificó que el circuito 3D se muestra (no se verificó, solo se cambió `trackIndex`).
- *FPS registrados*: indica si se midieron frames por segundo (no se registraron datos).
- *método de acceso*: cómo se cambió de circuito (principalmente `page.evaluate` setear `window.trackIndex`; no se usaron clics UI porque la UI de selección no fue interactuada reliably).
- *estado de validación*: **Pendiente** — se requiere una sesión de pruebas manuales o una nueva ejecución automatizada con mayor tiempo para completar los 15 circuitos.

---

## Conclusiones y pendientes

1. **Capturas:** Solo hay 3 capturas de menú; ninguna muestra un circuito.  
2. **FPS:** No hay datos de FPS registrados.  
3. **Navegación de circuitos:** Se intentó cambiar `window.trackIndex` mediante `page.evaluate`, pero el script `phase2-3-audit.js` no terminó; por lo que no se pudo validar visualmente ningún circuito.  
4. **Próximos pasos:** Es necesario ejecutar una nueva sesión automatizada (o validación manual) con tiempo suficiente para:  
   - Hacer clic en la UI de selección de circuitos (o usar `page.evaluate` con suficiente espera).  
   - Capturar pantalla de cada circuito.  
   - Medir FPS durante 10 s por circuito.  
   - Registrar consola y errores WebGL.

*Este informe se basa exclusivamente en la evidencia existente. Datos ausentes están marcados como **NO COMPROBADO**.*
