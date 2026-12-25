# Snowboard Dinos — Android

El HTML original permanece intacto en la raíz del repositorio. La compilación crea una copia en `www/index.html` y aplica optimizaciones de rendimiento solo a esa copia empaquetada.

## Optimizaciones móviles

- Presupuesto de píxeles y resolución adaptativa para evitar renderizar a una resolución excesiva en pantallas de alta densidad.
- Menos partículas de nieve y menor tasa de emisión en Android.
- Mapa de sombras de menor coste y filtrado más ligero.
- Menos muestras de antialiasing y postprocesos costosos en móviles.
- Eliminación de una asignación temporal por fotograma en el seguimiento de la nieve.
- Diagnóstico accesible desde la consola mediante `window.snowPerf()` (FPS, tiempo estimado de fotograma, escala, mallas, mallas activas, partículas y WebGL).

## Compilación y pruebas

1. `npm run prepare:web` copia el HTML original sin modificar.
2. `npm run optimize:web` aplica las transformaciones con comprobación estricta de coincidencias.
3. `npm run test:perf` verifica que todas las optimizaciones estén presentes.
4. Capacitor sincroniza los assets y Gradle genera la APK.

GitHub Actions ejecuta estas comprobaciones en cada PR y al publicar cambios en `main`. La APK debug queda disponible como artefacto `snowboard-dinos-debug-apk`.

Las métricas de Actions no sustituyen una prueba en el teléfono real; el diagnóstico `window.snowPerf()` permite comprobar el rendimiento durante la partida en Android.
