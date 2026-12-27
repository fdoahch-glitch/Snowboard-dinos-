# Informe Primera Carrera – Snowboard Dinos (Playwright)

## Configuración
- Servidor: http://localhost:8082
- Browser: Chromium (Playwright undefined)
- Modo: headless=false (visible)
- Viewport: 1280x720

## Pasos ejecutados
- Se abrió la página http://localhost:8082.
- Se esperó a que Babylon.js estuviera disponible (window.BABYLON).
- Se diagnosticó el contexto WebGL del canvas.
- Se mostró el menú principal (#menu).
- Se hizo clic en el botón "Jugar".
- Se intentó seleccionar Sunny Mountain (data-track="0") en el panel de pistas.
- Se intentó iniciar la carrera con el botón "▶ ¡A correr!" (id="start").
- Se esperó a que aparecieran indicadores de renderizado (HUD + mallas).
- Se capturaron pantallas en los hitos.

## Resultados por paso
- Menú principal mostrado: sí
- Clic en "Jugar": sí
- Panel de pistas detectado: sí
- Sunny Mountain (data-track="0") seleccionado: no
- Carrera renderizada detectada: no
- Captura de carrera: no
- Captura sin carrera: sí

## Consola JavaScript
Se capturaron 2 mensajes de consola.
No se capturaron errores JavaScript.

## Diagnóstico WebGL/ Babylon.js
- Babylon.js disponible: true
- Engine definido: false
- webGLVersion: null
- Scene meshes count: 0
- Active camera: false
- Canvas context webgl2: undefined
- Canvas context webgl1: undefined

## Capturas generadas
- 01_menu.png
- 02-sin-carrera.png

--- Fin del informe ---