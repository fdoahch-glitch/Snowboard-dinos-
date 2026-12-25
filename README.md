# Snowboard Dinos — Android

El HTML original del juego se conserva en la raíz del repositorio y no se modifica durante la preparación Android.

## Estructura

```
.
├── Snowboard_Kids_2_Babylon_WebGL2_OFFLINE (2)(1).html  # fuente original
├── package.json
├── capacitor.config.json
├── scripts/
│   └── prepare-web.mjs                                  # prepara la copia web
├── www/
│   └── index.html                                       # generado desde el original
└── .github/
    └── workflows/
        └── android-apk.yml                              # compila APK en GitHub Actions
```

## Cómo se empaqueta

1. Se copia el HTML original, sin dividirlo ni editarlo, a `www/index.html`.
2. Capacitor genera el proyecto nativo Android.
3. Capacitor sincroniza la web dentro de los assets de Android.
4. Gradle compila una APK de depuración.
5. GitHub Actions publica la APK como artefacto descargable.

Dentro del proyecto Android generado, la parte web queda empaquetada en la estructura de assets de Capacitor (por ejemplo, `android/app/src/main/assets/public/index.html`). El proyecto Android y la APK son resultados generados en el entorno de compilación; no se guardan como archivos fuente en este repositorio.

## Compilación

En GitHub Actions se ejecuta automáticamente al actualizar el HTML original o la configuración Android. También se puede iniciar manualmente desde la pestaña **Actions** con **Android APK** → **Run workflow**.

La APK de depuración se entrega como artefacto `snowboard-dinos-debug-apk`.
