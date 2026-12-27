# Snowboard con dinosaurios chilenos — Android

(El nombre definitivo del juego está por elegirse.)

El juego completo está en [`juego.html`](juego.html): un solo archivo que funciona sin conexión, con Babylon.js incluido. La compilación lo copia a `www/index.html` y Capacitor lo empaqueta en la APK.

## Compilar y probar

1. `npm install`
2. `npm run prepare:web`
3. `npm run test:game` abre el juego y arranca las 15 pistas (requiere `npx playwright install chromium`).
4. `npx cap add android && npx cap sync android`, y luego `./gradlew assembleDebug` dentro de `android/`.

GitHub Actions hace estos pasos en cada PR y al publicar en `main`, y deja la APK como artefacto `snowboard-dinos-debug-apk`.

Para revisar el rendimiento en el teléfono, `window.snowPerf()` en la consola muestra FPS, mallas y escala de resolución.
