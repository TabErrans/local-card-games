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
Shithead tiene **52 → 32 → 1** unidades; Estratega y Adaptativo usan **78 → 32 → 1**,
incluyendo las cartas conservadas tras cada posible jugada. Cada acción legal
recibe una puntuación y se juega la de mayor valor.

El objetivo de entrenamiento seleccionado premia ganar y penaliza ligeramente
las tablas. Su candidato ganó **683 de 1.000 partidas contra Base** en la
comparativa registrada. Adaptativo sigue aprendiendo de partidas humanas
elegibles, pero cada actualización se comprueba por error de predicción, no con
un torneo nuevo: más reciente no garantiza mejor juego.
[Modelos, entrenamiento y pruebas de selección](code/docs/models.es.md).

## Licencia

Copyright © 2026 Brian Herreño. El código original del proyecto se publica bajo
[GNU GPL v3.0](LICENSE) (`GPL-3.0-only`). El código y las ilustraciones de terceros
conservan sus propias licencias; consulta [NOTICE](NOTICE).
