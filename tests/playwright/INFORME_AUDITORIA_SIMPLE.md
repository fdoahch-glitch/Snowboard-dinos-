# Informe Simple Auditoría Playwright – Snowboard Dinos

## Configuración
- Servidor: http://localhost:8082
- Browser: Chromium (Playwright undefined)
- Modo: headless=false (visible)
- Resolución viewport: 1280x720

## Resultados claves
- Canvas encontrado: sí
- WebGL info: "engine no definido"
- Mensajes consola capturados: 0
- Errores JS capturados: 0
- Capturas guardadas en: D:\proyectos\Snowboard-dinos-\tests\playwright\screenshots

## Registros completos
```
2026-12-26T04:09:24.105Z === INICIO AUDITORIA SIMPLE PLAYWRIGHT ===
2026-12-26T04:09:24.105Z Servidor: http://localhost:8082
2026-12-26T04:09:24.468Z Navegando a http://localhost:8082
2026-12-26T04:09:25.516Z Esperando canvas #renderCanvas...
2026-12-26T04:09:40.517Z Timeout o error al encontrar canvas: page.waitForSelector: Timeout 15000ms exceeded.
Call log:
[2m  - waiting for locator('canvas#if_renderCanvas') to be visible[22m

2026-12-26T04:09:40.525Z Canvas encontrado (selector generico).
2026-12-26T04:09:40.537Z Información WebGL: "engine no definido"
2026-12-26T04:09:40.538Z Capturando menú principal...
2026-12-26T04:09:40.737Z Captura menu-principalGuardada.
2026-12-26T04:09:40.738Z Buscando botón de iniciar...
2026-12-26T04:09:40.741Z Botón Start localizado, boundingBox: null
2026-12-26T04:09:40.741Z --- Consola (0 mensajes) ---
2026-12-26T04:09:40.741Z --- Errores JS (0) ---
2026-12-26T04:09:40.741Z Cerrando navegador.
```

## Próximos pasos
- Navegar por los 15 circuitos.
- Medir FPS y tiempos de carga.
- Capturas adicionales de gameplay.

--- Fin del informe ---