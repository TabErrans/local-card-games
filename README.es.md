# Juegos de cartas locales

[![Linux · Windows · Android](https://github.com/TabErrans/local-card-games/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/TabErrans/local-card-games/actions/workflows/ci.yml)
[![License: GPL-3.0](https://img.shields.io/badge/license-GPL--3.0-blue)](LICENSE)

[English](README.md) · **Español**

[Descargar APK Android](https://github.com/TabErrans/local-card-games/releases/tag/v0.5.1) · [Compilar una APK](code/android/README.es.md)

Consulta la versión instalada al final del menú de Shithead.

![Cartas conectadas a una red neuronal](code/docs/images/cards-neural-cover.png)

Juega a **Shithead** contra una IA local, sin cuentas ni conexión durante las partidas.
Puedes elegir baraja francesa o española, e interfaz en inglés o español.

**Juegos experimentales:** Brisca queda como prototipo para experimentar con agentes
y ampliarlo en el futuro, fuera del juego principal soportado. Incluye motor de
reglas, reproducción entre agentes aleatorios y un prototipo neuronal separado.
La reproducción no representa una partida entre dos redes neuronales.

<details>
<summary>Captura del juego</summary>

<img src="code/docs/images/mobile-game.png" alt="Partida de Shithead en vertical" width="300">

</details>

## Abrir y jugar

Descarga y descomprime el paquete de tu plataforma en una carpeta propia:

- **Linux:** doble clic en **Play**.
- **Windows:** doble clic en **Play.cmd**.
- **Android:** instala la APK y abre **Cartas locales**.

En PC necesitas Python 3.11 o posterior. El primer inicio permite elegir idioma
e instalar lo que falte: Godot y NumPy. Esa instalación necesita Internet;
después puedes jugar sin conexión. La APK ya incluye sus dependencias.

La IA viene entrenada. Tus partidas se guardan localmente, con un límite de
almacenamiento configurable. En **Menú** puedes ver estadísticas y exportar el
historial; tú decides si compartes el archivo y con quién.

El código está en `code/`. [Instalación y pruebas](code/docs/ci.es.md) ·
[Actualizaciones](code/docs/updates.es.md) ·
[Exportar partidas](code/docs/history-transfer.es.md) ·
[Créditos](code/interface/CREDITS.es.md).

## Jugadores neuronales locales

**Dificultades de Shithead** · Fácil usa Base, Medio usa Estratega y Difícil usa
Maestro. **Adaptativo es el modo predeterminado** y aprende localmente a partir de Maestro.

### De Estratega a Maestro con 91 partidas contra una persona

Entrenamos a Estratega con **91 partidas contra una persona** (71 en Adaptativo
y 20 en Fácil). Las jugadas de ambos participantes aportaron 7.725 ejemplos.
Maestro conserva la arquitectura de Estratega y usa los pesos aprendidos.

En 1.000 repartos nuevos, jugando dos veces cada uno e intercambiando los
asientos, **Maestro ganó 216 partidas más que Estratega**. Ganó el 59,03 % de
las 1.196 partidas con vencedor y el 35,30 % del total.

![Maestro ganó 706 partidas y Estratega 490. Hubo 803 empates y una partida sin terminar.](code/docs/images/maestro-es.svg)

Con un punto por victoria y medio por empate, Maestro obtuvo el **55,40 %**
de los puntos en las 1.999 partidas terminadas. La prueba usó la baraja francesa,
la variante clásica y el tres transparente. Cada actualización de Adaptativo
se evalúa por su error de predicción. Su rendimiento puede variar.

[Modelos y entrenamiento](code/docs/models.es.md#maestro-v1) · [Resultados y prueba reproducible](code/docs/maestro.md)

<details>
<summary>Exportar tu historial</summary>

![Export history](code/docs/images/history-export-es.png)

Ventana de PC con datos de ejemplo. Android también ofrece **Compartir…**.

</details>

## Experimento de aprendizaje y aportación de partidas

**Hipótesis:** ¿continuar entrenando la MLP sencilla de Estratega con partidas humanas acumuladas
mejora su juego en Shithead frente a sus pesos iniciales congelados? Es una
pregunta abierta, no una mejora garantizada. Adaptativo actualiza los pesos del
mismo modelo 78 → 32 → 1; los historiales son sus datos de entrenamiento.

En móvil se mantiene el aprendizaje ligero con todas las partidas elegibles
acumuladas. Se aceptan pesos distintos si su MSE de validación no supera en más
del 3 % al de los últimos pesos aceptados; en caso contrario se conservan estos.
Eso **no** garantiza la mejor tasa histórica de victorias. Rechazar una
actualización tampoco identifica partidas malas ni las excluye automáticamente.

Con suficientes historiales (por ejemplo 500–1.000 partidas), planteamos análisis
separados en PC: validación cruzada agrupando partidas completas, entrenamientos
repetidos desde los mismos pesos y evaluación con repartos reservados, rivales
fijos y posiciones alternadas. Los historiales de varios voluntarios aportarían
variedad. Se podrá estudiar el efecto de incluir o excluir grupos, conservando
los registros y etiquetando exclusiones sin borrar partidas. Son herramientas
futuras de investigación, no trabajo adicional que ejecute el móvil.

Para contribuir: **Menú → Exportar historial → Guardar copia…**, o **Compartir…**
en Android. Revisa el archivo y abre una [incidencia en GitHub](https://github.com/TabErrans/local-card-games/issues/new)
con título “Training history contribution”, adjuntando el JSON dentro de un ZIP
e indicando que permites usarlo para entrenar y evaluar este proyecto. Es
voluntario y manual. Incluye jugadas, resultados, fechas e identificadores de
pesos; publicar en GitHub vincula la aportación a tu cuenta, por lo que no
prometemos anonimato completo. [Guía de exportación](code/docs/history-transfer.es.md).

El experimento actual usa únicamente la MLP sencilla de Estratega. Las [lecturas y posibles pruebas futuras en PC](code/docs/models.es.md#lecturas-para-futuras-pruebas-en-pc) quedan separadas del juego implementado.

## Licencia

Copyright © 2026 Brian Herreño. El código original del proyecto se publica bajo
[GNU GPL v3.0](LICENSE) (`GPL-3.0-only`). El código y las ilustraciones de terceros
conservan sus propias licencias; consulta [NOTICE](NOTICE).
