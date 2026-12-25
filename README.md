# Jurásico Nevado — Android

Este repositorio prepara la compilación APK mediante GitHub Actions.

## Archivo del juego pendiente
El archivo fuente del juego debe quedar en `www/index.html`. Copia allí el HTML original **Snowboard_Kids_2_Babylon_WebGL2_OFFLINE (2).html** (renómbralo a `index.html`). No se debe reemplazar ni recortar el contenido del juego.

## Compilar
Al subir el archivo y el resto del proyecto a `main`, GitHub Actions ejecutará Capacitor y generará `app-debug.apk` como artefacto descargable.

Al publicar una etiqueta `vX.Y.Z`, Actions adjuntará el APK al GitHub Release.

## Actualizador
El botón ACTUALIZAR consulta la última publicación de este repositorio y permite descargar el APK. Android requiere que cada APK de actualización esté firmado con la misma clave que la instalación previa. El workflow de prueba genera APK debug; configurar firma de producción antes de distribuir actualizaciones instalables.
