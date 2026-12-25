# Snowboard Dinos — Android

El HTML original permanece intacto en la raíz del repositorio. La compilación crea una copia en `www/index.html`, integra Cordillera Austral y Valle Jurásico en esa copia y empaqueta los recursos Blender para funcionar offline en Capacitor.

## Mundo 01 — Cordillera Austral

- Descenso abierto basado en la línea central JSON, con interpolación Catmull-Rom y sin cierre de vuelta.
- GLB generado por Blender y cargado mediante Babylon.js desde `www/assets`.
- Tres huecos físicos en la malla, vinculados a la mecánica existente de salto cargado.
- Si no se alcanza un salto, el jugador cae y reaparece antes del hueco para intentarlo de nuevo.
- La IA mantiene y libera el salto en las zonas de lanzamiento.
- La pista sustituye el trazado del nivel 10 (Glaciar Final); los otros niveles y el HTML fuente original se conservan.

## Mundo 02 — Valle Jurásico

- Pista de descenso abierta, no ovalada, construida íntegramente en Blender con curvas encadenadas, peraltes y cambios de altura.
- Cuatro huecos de salto reales en la malla, con zonas de lanzamiento y aterrizaje.
- Entorno 3D Blender: helechos, cícadas, araucarias, rocas volcánicas, río glaciar, volcán, fósiles y braquiosaurios.
- Exportación GLB + línea central JSON; Babylon.js utiliza la línea central para guiar el descenso y el GLB para mostrar toda la geometría.
- Reemplaza el trazado original del nivel 1 (Valle Jurásico); el HTML fuente original permanece intacto.

## Compilación y pruebas

1. `npm run prepare:web` copia el HTML original y los assets del mundo sin modificar el HTML fuente.
2. `npm run integrate:world` aplica la integración solo a `www/index.html`.
3. `npm run optimize:web` aplica las optimizaciones móviles.
4. `npm run test:perf` y `npm run test:world` validan las optimizaciones, el GLB, el JSON y la sintaxis JavaScript.
5. Capacitor sincroniza los assets y Gradle genera la APK debug.

GitHub Actions ejecuta estas comprobaciones en el PR. La APK queda disponible como artefacto `snowboard-dinos-debug-apk`.

Las pruebas automatizadas no sustituyen una prueba en el teléfono real: hay que recorrer ambos descensos en Android y verificar visualmente sus curvas, saltos, aterrizajes, colisiones y llegada.
