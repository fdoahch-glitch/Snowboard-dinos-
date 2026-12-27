# VALIDACIÓN VISUAL Y ESTADO DE SCENE READY

## 1. Estado de Inicialización de Escena (scene.isReady)
| Tiempo | isReady | Waiting Items | Meshes | Not Ready (Mats/Tex) |
|--------|---------|---------------|--------|----------------------|
| 0s | false | 0 | 1816 | 142 / 0 |
| 5s | true | 0 | 1816 | 142 / 0 |
| 10s | true | 0 | 1816 | 142 / 0 |
| 20s | true | 0 | 1817 | 143 / 0 |

## 2. Actividad de Renderizado y Movimiento Visual
| Intervalo | Diferencia Visual (%) | ¿Hay movimiento real? |
|-----------|-----------------------|-----------------------|
| 0.0s -> 2.0s | 57.77% | SÍ |
| 2.0s -> 5.0s | 53.03% | SÍ |
| 5.0s -> 10.0s | 60.26% | SÍ |
| 10.0s -> 15.0s | 67.72% | SÍ |

**Diagnóstico Visual:**
Se detecta actividad visual consistente en el canvas.

## 3. Rendimiento (30 Segundos)
- **FPS Promedio:** 74.7
- **FPS Mínimo:** 71.1
- **FPS Máximo:** 78.0
- **Frame Time Promedio:** 13.39ms
- **Frame Time P95:** 15.30ms

## 4. Diagnóstico Final
**Resultado:** A. Carrera 3D funcionando y comprobada.

---
Informe generado por Playwright.