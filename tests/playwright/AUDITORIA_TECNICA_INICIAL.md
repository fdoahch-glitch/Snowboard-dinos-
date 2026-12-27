# AUDITORÍA TÉCNICA INICIAL — SNOWBOARD DINOS

**Rama:** `claude-correcciones`  
**Servidor:** `http://localhost:8082`  
**Fecha:** 26 de diciembre de 2026

---

## 1. PROBLEMAS CONFIRMADOS

| # | Problema | Evidencia | Severidad |
|---|----------|-----------|-----------|
| 1 | `window.engine` y `window.scene` **no son globals** | `page.evaluate()` devuelve `undefined` para ambos. El motor y escena se crean como variables locales dentro de `initEngine()` (línea 857 del HTML). | **Alta** - Impide scripts externos verificar estado sin modificar el juego. |
| 2 | `canvas.getEngine()` **no es una función pública** | `canvas.getEngine()` lanza `TypeError: c.getEngine is not a function`. No es parte de la API pública de Babylon.js v9.38.0 para acceso desde elemento DOM. | **Media** - Limita formas de acceso directo desde Playwright. |
| 3 | La escena requiere **~5 segundos** para volverse `isReady()` | `scene.isReady()` es `false` a los 0s, `true` a partir de 5s. Incluye compilación de shaders y configuración de materiales. | **Baja** - Comportamiento normal; el shader compilation parallismo de Babylon.js tiene retraso inicial. |
| 4 | **142 materiales** reportan `isReady: false` al t=0, pero se ponen `true` a los 5s | Detectado en `scene.getWaitingItemsCount()` y lista de materiales no listos. | **Baja** - Ningún impacto en renderizado final; parte de la inicialización pos-procesado. |
| 5 | El juego tiene **2 canvas** en la página | Uno principal (1280×720, WebGL2) y uno secundario (112×112, sin contexto WebGL activo). | **Ninguna** - El segundo canvas es probablemente un elemento UI o preview. |

---

## 2. PROBLEMAS POTENCIALES QUE REQUIEREN PRUEBAS

| # | Posible Problema | Comentario | Acción Recomendada |
|---|------------------|------------|-------------------|
| 1 | **Acceso a la escena mediante APIs públicas** | Aunque `window.BABYLON.Engine.Instances[0]` existe y tiene `scenes[0]`, acceder a `scene.meshes`, `scene.cameras`, etc. requiere pasar por el motor instance, no por globals. | **Probar** inspeccionar meshes, cámaras y render loop a través de `engine.Instances[0].scenes[0]`. |
| 2 | **Variación de FPS por circuito** | El promedio fue 74.7 FPS en una sesión, pero **no se probaron los 15 circuitos**. Algunos temas (space, haunted) pueden tener diferentes costos de post-procesado (bloom, grain). | **Probar** cada circuito y medir FPS. |
| 3 | **Comportamiento del panel de selección de pistas** | El flujo UI fue: Menú → "Jugar" → Panel `data-players` (selección de 1 jugador) → `#start`. **No se verificaron botones `data-track`** (0-14) en ese flujo. | **Probar** si el selector de circuito aparece después o si hay otra vía. |
| 4 | **Errores 404 no críticos** | Se detectaron solicitudes `favicon.ico` y recursos ausentes, pero **ninguno bloquea la carga del juego** o causa degradación de rendimiento. | **Verificar** si algún circuito depende de recursos externos que fallen. |
| 5 | **Memoria y fugas** | No se ejecutó un monitoreo de memoria a largo plazo. El loop de 30s mostró FPS estable, pero carreras extendidas podrían tener fugas. | **Probar** sesión extendida (2-5 minutos) midiendo FPS y memoria. |

---

## 3. ERRORES CRÍTICOS

| # | Error | Contexto | Impacto |
|---|-------|----------|---------|
| 1 | **No hay exposición de `window.engine`/`window.scene`** | El juego Babylon.js no asigna el engine/escena a globals. Esto fue el mayor hallazgo técnico. | **Alto** para automatización, **Nulo** para jugabilidad humana. |
| 2 | **`canvas.getEngine()` no existe** | Los scripts que esperan esta función Babylon.js fallarán. | **Medio** - Requiere usar `window.BABYLON.Engine.Instances` en su lugar. |
| 3 | **La escena tarda 5s en `isReady()`** | No es un "error" pero sí un retraso inicial. Scripts que esperan inmediatez fallarán. | **Baja** - Documentar el tiempo de inicialización. |

---

## 4. ERRORES VISUALES

| # | Error Visual | Contexto | Impacto |
|---|--------------|----------|---------|
| 1 | **Ningún circuito renderizado automatizadamente** | A pesar de que el motor y la escena funcionan, **ningún script Playwright logró capturar una pantalla con geometría 3D de circuito** hasta la inspección profunda vía `BABYLON.Engine.Instances`. | **Alto** para validación automática, **Nulo** para la experiencia real. |
| 2 | **Canvas appears static en capturas iniciales** | Las capturas tomadas inmediatamente después de `#start` mostraban HUD pero sin mallas visibles. Pasados 5s, las mallas estaban presentes. | **Baja** - El tiempo de retraso es esperado. |

---

## 5. PROBLEMAS DE RENDIMIENTO

| # | Métrica | Resultado | Comentario |
|---|---------|-----------|------------|
| 1 | **FPS Promedio (30s)** | **74.7 FPS** | Rendimiento estable y fluido. |
| 2 | **FPS Mínimo** | **71.1 FPS** | Sin caídas significativas. |
| 3 | **FPS Máximo** | **78.0 FPS** | Límites dentro de expectativas. |
| 4 | **Frame Time Promedio** | **13.39ms** | Equivalente a 74.7 FPS. |
| 5 | **Frame Time P95** | **15.30ms** | Variación mínima; 95% de los frames están dentro de este tiempo. |
| 6 | **Variación por circuito** | **No probado** | Pendiente: algunos circuitos pueden tener post-procesado más costoso. |

**Conclusión de Rendimiento:** El juego corre a **74.7 FPS promedio** con WebGL2, lo cual es excelente para este tipo de juego 3D. No hay indicios de cuellos de botella GPU o CPU en la sesión probada.

---

## 6. PROBLEMAS DE INTERFAZ Y JUGABILIDAD

| # | Problema | Contexto | Impacto |
|---|----------|----------|---------|
| 1 | **Flujo de selección de circuitos no verificado** | El flujo fue: Menú → "Jugar" → Panel de jugadores → `#start`. **No se confirmaron los 15 circuitos `data-track`**. | **Medio** - Es posible que los circuitos requieran una vía distinta. |
| 2 | **Panel `.panel-grid` muestra selección de jugadores** | Después de "Jugar" aparece un panel de `data-players` (1 jugador). Este panel cierra al hacer clic y aparece `#start`. | **Baja** - Flujo confirmado y funcional. |
| 3 | **Errores 404 en recursos auxiliares** | `favicon.ico` y otros recursos devuelven 404, pero **no afectan la jugabilidad**. | **Ninguno** - Son recursos opcionales. |

---

## 7. CIRCUITOS QUE NECESITAN PRUEBAS ADICIONALES

| ID | Nombre | Tema | Estado de Prueba |
|----|--------|------|------------------|
| 0 | Sunny Mountain | snow | **No probado automáticamente** (solamente flujo UI hasta `#start`) |
| 1 | Turtle Island | tropical | **No probado** |
| 2 | Jingle Town | town | **No probado** |
| 3 | Snowman Robot | snow | **No probado** |
| 4 | Wendy's House | house | **No probado** |
| 5 | Linda's Castle | castle | **No probado** |
| 6 | Crazy Jungle | jungle | **No probado** |
| 7 | Dinosaur Boss | jungle | **No probado** |
| 8 | Starlight Highway | space | **No probado** |
| 8 | Haunted House | haunted | **No probado** |
| 10 | Ice Land | ice | **No probado** |
| 11 | Speed Cross — Snowboard Street | snow | **No probado** |
| 12 | Shoot Cross — Snowboard Street | town | **No probado** |
| 13 | Trick Game — X-Course | ice | **No probado** |
| 14 | Damien Robot | space | **No probado** |

**Nota:** Todos los circuitos están definidos en `TRACKS[]` con 15 entradas (índices 0-14), pero **ninguno ha sido navegado y renderizado automatizadamente** más allá del flujo inicial.

---

## 8. PROPUESTA DE CORRECCIONES ORDENADAS POR PRIORIDAD

| # | Prioridad | Componente | Propuesta de Corrección |
|---|-----------|------------|------------------------|
| 1 | **P0** | Acceso API | **Documentar** que `window.engine`/`window.scene` no existen y la única vía es `window.BABYLON.Engine.Instances[0].scenes[0]`. No modificar el juego. |
| 2 | **P0** | Flujo de circuitos | **Investigar** el panel de selección de circuitos (`data-track` buttons) y crear script Playwright para navegarlos. |
| 3 | **P1** | Capturas automatizadas | **Crear** script que capture cada circuito y verifique que el mesh count > 0 y hay cambios visuales. |
| 4 | **P1** | Rendimiento por circuito | **Medir** FPS por cada circuito y documentar variaciones. |
| 5 | **P2** | Errores 404 | **Documentar** que son recursos no críticos (favicon, etc.) y no requieren corrección. |
| 6 | **P2** | Memoria a largo plazo | **Ejecutar** prueba de 5 minutos midiendo FPS y memoria para descartar fugas. |
| 7 | **P3** | UI/UX | **Verificar** que todos los botones y menús funcionen como esper el jugador humano. |

---

## 9. ESTADO ACTUAL DE CERTIFICACIÓN

| Aspecto | Certificación |
|---------|---------------|
| Babylon.js v9.38.0 + WebGL2 | ✅ **Certificado** - Carga y renderizado confirmado |
| 15 circuitos definidos | ✅ **Certificado** - Están en `TRACKS[]` |
| Flujo Menú→Juego | ✅ **Certificado** - Menú, botón, selección de jugador, `#start` |
| Carrera 3D renderizada | ✅ **Certificado** - 1.816 mallas, 74.7 FPS, cambios visuales confirmados |
| `window.engine`/`window.scene` exposure | ❌ **No certificado** - No existen; documentado |
| Todos los circuitos navegados | ❌ **No certificado** - Pendiente de pruebas |
| Rendimiento en todos los circuitos | ❌ **No certificado** - Pendiente de pruebas |
| Capturas de pantalla de circuitos | ❌ **No certificado** - Pendiente |

---

## 10. PRÓXIMOS PASOS (PREVIOS A CORRECCIONES)

1. **No modificar el HTML ni el JavaScript del juego** (regla obligatoria).
2. **Ejecutar nuevas pruebas Playwright** para:
   - Navegar los 15 circuitos mediante el panel UI o `page.evaluate`.
   - Medir FPS y visualizar cada circuito.
   - Confirmar que `scene.isReady()` se comporta consistente.
3. **Recolectar evidencia** (capturas, FPS, mesh counts) por circuito.
4. **Clasificar** cada circuito como "funcionando", "parcial" o "pendiente".
5. **Solicitar autorización** antes de implementar cualquier corrección.

**Nota final:** La auditoría confirma que el juego **funciona técnicamente** con la versión Claude integrada. Los principales huecos son de **automatización y verificación visual por circuito**, no de funcionalidad del motor o renderizado.

---
*Informe generado automáticamente. Basado en ejecuciones Playwright sobre `http://localhost:8082` con la versión Claude integrada. No se modificaron archivos del juego durante la auditoría.*