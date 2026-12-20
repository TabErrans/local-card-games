# Juegos de cartas locales

[![Linux · Windows · Android](https://github.com/TabErrans/local-card-games/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/TabErrans/local-card-games/actions/workflows/ci.yml)
[![License: GPL-3.0](https://img.shields.io/badge/license-GPL--3.0-blue)](LICENSE)

[English](README.md) · **Español**

[Descargar APK Android](https://github.com/TabErrans/local-card-games/releases/tag/v0.4.0) · [Compilar una APK](code/android/README.es.md)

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

Las redes usan **Python y NumPy**, con entrenamiento e inferencia implementados
en el proyecto: no Keras, TensorFlow ni un servicio remoto de IA. La red Base de
Shithead tiene **52 → 32 → 1** unidades; Estratega usa **78 → 32 → 1**, tanto con pesos fijos como en modo Adaptativo,
incluyendo las cartas conservadas tras cada posible jugada. Cada acción legal
recibe una puntuación y se juega la de mayor valor.

El objetivo de entrenamiento seleccionado premia ganar y penaliza ligeramente
las tablas. Su candidato ganó **683 de 1.000 partidas contra Base** en la
comparativa registrada. Adaptativo sigue aprendiendo de partidas humanas
elegibles, pero cada actualización se comprueba por error de predicción, no con
un torneo nuevo: más reciente no garantiza mejor juego.
[Modelos, entrenamiento y pruebas de selección](code/docs/models.es.md).

<details>
<summary>Exportar tu historial</summary>

![Export history](code/docs/images/history-export-es.png)

Ventana de PC con datos de ejemplo. Android también ofrece **Compartir…**.

</details>

## Experimento de aprendizaje y aportación de partidas

**Hipótesis:** ¿continuar entrenando Estratega con partidas humanas acumuladas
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

Referencias: la [tesis de Singh sobre Briscola](https://thesis.unipd.it/handle/20.500.12608/45650)
estudia DQN/PPO para elegir cartas contra rivales aleatorios y de reglas. Hemos
verificado el planteamiento del resumen, no los resultados completos.
[Deep Q-learning from Demonstrations (Hester y otros, 2018)](https://arxiv.org/abs/1704.03732)
estudia demostraciones humanas en Atari, no cartas. Una referencia aporta el
contexto del juego y otra el del aprendizaje con experiencia humana; ninguna
demuestra nuestra hipótesis en Shithead. Nuestro entrenamiento NumPy no implementa
DQN, PPO ni DQfD.

## Licencia

Copyright © 2026 Brian Herreño. El código original del proyecto se publica bajo
[GNU GPL v3.0](LICENSE) (`GPL-3.0-only`). El código y las ilustraciones de terceros
conservan sus propias licencias; consulta [NOTICE](NOTICE).
