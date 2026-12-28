# Snowboard con dinosaurios chilenos — Android

(El nombre definitivo del juego está por elegirse.)

El juego está en [`juego.html`](juego.html), con Babylon.js incluido, y usa los modelos de `assets/`. Todo funciona sin conexión: la compilación copia ambos a `www/` y Capacitor los empaqueta en la APK. Como carga archivos, en un computador hay que abrirlo desde un servidor local (por ejemplo `npx serve www`), no con doble clic.

Las pistas, los objetos, las tablas y los personajes se generan con Blender; ver [`art/LEEME.md`](art/LEEME.md).

## Compilar y probar

1. `npm install`
2. `npm run prepare:web`
3. `npm run test:game` abre el juego y arranca las 15 pistas (requiere `npx playwright install chromium`).
4. `npx cap add android && npx cap sync android`, y luego `./gradlew assembleDebug` dentro de `android/`.

GitHub Actions hace estos pasos en cada PR y al publicar en `main`, y deja la APK como artefacto `snowboard-dinos-debug-apk`.

Para revisar el rendimiento en el teléfono, `window.snowPerf()` en la consola muestra FPS, mallas y escala de resolución.
