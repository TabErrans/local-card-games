# Modelos y selección

[English](models.md) · **Español**

El juego usa **NumPy**, no Keras, TensorFlow ni PyTorch. El proyecto implementa
directamente la predicción, la retropropagación y las actualizaciones Adam.
Así el entorno local es pequeño y los cálculos se pueden leer. Godot dibuja la
interfaz; Python ejecuta reglas y modelos, integrado en la APK en Android.

| Modelo de Shithead | Arquitectura | Función |
| --- | --- | --- |
| Base | 52 entradas → 32 unidades tanh → 1 puntuación lineal | Referencia conservada |
| Estratega | 78 → 32 → 1 | Añade cantidades de cartas por valor antes y después de jugar |
| Maestro | 78 → 32 → 1 | Pesos de Estratega ajustados con 91 partidas humanas |


El motor proporciona las acciones legales. La red puntúa cada acción con la
mano propia y la información observable: tamaños de manos, montón, cartas por
robar y fase. No ve las identidades de las cartas ocultas del rival. Se elige
la mayor puntuación; estos valores **no son probabilidades**. Brisca tiene otra
red NumPy que predice puntos netos de la próxima baza, no esta política de Shithead.

## ¿Qué significan 52 → 32 → 1 y 78 → 32 → 1?

La red recibe un vector para **cada acción legal candidata**. Las 32 unidades
intermedias combinan esas entradas mediante `tanh`, cuyos resultados están entre
−1 y 1. El **1 final** significa un único número de salida, no una nota sobre uno.
Esa puntuación lineal no está limitada a ese intervalo: se compara con las demás
jugadas permitidas para elegir la mayor.

## ¿Qué información recibe cada modelo?

Las 52 entradas de Base se distribuyen así, numeradas **desde uno**:

| Posiciones | Información |
| --- | --- |
| 1–8 | Cantidades de cartas en ambas manos, visibles y ocultas restantes; tamaño del mazo y del montón |
| 9–10 | Valor efectivo del montón y cantidad de cartas consecutivas del mismo valor impreso en su parte superior |
| 11–13 | Fase actual: mano, visibles u ocultas |
| 14–15 | Si la acción consiste en recoger o revelar una oculta |
| 16–20 | Valor y cantidad de cartas propuestas; si su valor es 2 o 10 y si barre el montón |
| 21–24 | Cantidad de especiales propias (2/3/10), valor medio de la mano y total de cartas restantes de cada jugador |
| 25–51 | Indicador de preparación y dos grupos de 13 cantidades por valor: visibles propuestas y mano conservada; cero fuera de la preparación |
| 52 | Si está activada la retirada automática de cuatro iguales en mano |

Los valores se dividen por constantes en el [codificador de Base](../games/shithead/network.py).
No son probabilidades. Durante la preparación, los grupos siguen el orden
As, 2, …, Rey y las cantidades se dividen entre tres.

**Estratega conserva esas 52 entradas y añade 26:**

| Posiciones | Información nueva |
| --- | --- |
| 53–65 | Cuántas cartas de cada valor hay en la mano jugable, o en las visibles si ya no queda mano |
| 66–78 | Cuántas cartas de cada valor conservaría tras la acción propuesta |

Estos dos grupos siguen el orden **2, 3, 4, …, Rey, As** y dividen las cantidades
entre cuatro. Con dos treses, la entrada actual del tres vale `0,5`. Si tira uno,
la entrada de lo conservado vale `0,25`; si tira los dos, vale `0`. Así Estratega
recibe explícitamente qué conserva al dividir un grupo; Base no tiene ese detalle
durante el juego normal. En preparación describe la mano que quedaría; al recoger
incluye el montón conocido. Se calcula **antes de robar cartas desconocidas,
revelar ocultas o retirar cuatro iguales automáticamente**: no predice todo el turno.
No revela la mano oculta del rival ni incorpora una memoria completa de las cartas
ya jugadas. [Codificador de 78 entradas](../games/shithead/network_inventory.py).

## Maestro v1

Maestro parte de [Estratega v1](../games/shithead/models/estratega_v1.npz).
Conserva las 78 entradas, las 32 unidades ocultas con activación tanh y la salida
lineal. Al reproducir 71 partidas en Adaptativo y 20 en Fácil contra una persona,
obtuvimos 7.725 ejemplos de ambos jugadores. El entrenamiento usó Adam durante
12 épocas con una tasa de aprendizaje de 0,0003 y lotes de 512 ejemplos.
Elegimos los [pesos de Maestro](../games/shithead/models/maestro_v1.npz) con
el menor error cuadrático medio en el conjunto de validación.

En la [prueba directa](maestro.md), Maestro ganó 706 partidas y Estratega 490.
Hubo 803 empates por repetición y una partida alcanzó el límite de turnos.
El resultado mide esta versión concreta frente a Estratega.

Difícil conserva esos pesos. Adaptativo, el modo predeterminado, parte de ellos
y guarda sus actualizaciones por separado. Tras cada partida elegible, acepta
los pesos nuevos si cambian y el error de validación no supera en más de un
3 % al de los últimos pesos aceptados.

## Rivales fijos y modo Adaptativo

- **Fácil · Base** usa las 52 entradas originales.
- **Medio · Estratega** usa los pesos fijos de referencia de 78 entradas.
- **Difícil · Maestro** usa [Estratega entrenado con 91 partidas](maestro.md).
- **Adaptativo** parte de Maestro y actualiza la misma arquitectura de 78 entradas
  con partidas locales. Las partidas en Difícil quedan fuera del entrenamiento.

Al terminar una partida humana elegible contra Adaptativo, se guarda y se encola
el reentrenamiento local **automáticamente**, sin pulsar ningún botón. Solo entran
partidas contra el linaje seleccionado; las jugadas de ambos participantes generan
ejemplos. Cuando hay una partida nueva elegible, se entrena con **todas las
partidas elegibles acumuladas**, no solo con la última. Las ya procesadas no
disparan otro entrenamiento por sí solas. Se ejecuta un entrenamiento cada vez. Si se aceptan los pesos nuevos,
se usarán en una partida posterior, nunca a mitad de la actual. En Android, si se
cierra el proceso, las partidas guardadas pendientes se procesan al volver a abrir.
Si se llena el límite de historial, las partidas nuevas no se guardan ni entrenan.

«Mejor versión de pesos» se refiere al linaje elegido en la comparación siguiente.
Adaptativo **no celebra un torneo después de cada partida humana**: acepta
actualizaciones según el error de validación. Reentrenar puede mejorar el juego,
pero no garantiza que cada checkpoint aceptado consiga más victorias.

El entrenamiento reconstruye partidas completas, asigna objetivos según el
resultado con descuento temporal y minimiza el error cuadrático medio (MSE)
mediante Adam. El objetivo seleccionado es ganar +1, perder −1, tablas por
bloqueo verificado −0,1, con descuento 0,97 y sin premio intermedio por quitarse
cartas. Los experimentos anteriores también probaron recompensas por progreso.

## ¿Por qué se eligió este objetivo?

El experimento registrado comparó recompensas por tablas de 0, −0,1, −0,2 y −0,5
con las mismas 10.000 partidas simuladas, 1.000 de validación y 20 épocas.
Se eligió −0,1 por la suma de victorias preliminares frente a Base y al modelo
anterior. Después se evaluó con semillas nuevas e intercambiando los asientos:

| Enfrentamiento | Victorias | Derrotas | Tablas | Total |
| --- | ---: | ---: | ---: | ---: |
| Candidato elegido contra Base | 683 | 265 | 52 | 1.000 |
| Candidato elegido contra el anterior | 651 | 276 | 73 | 1.000 |
| Anterior contra Base | 543 | 315 | 142 | 1.000 |

Consulta el [informe agregado](model-selection.json) y el
[código del experimento](../tools/experiment_draw_rewards.py).
Son resultados históricos de ese candidato: no demuestran que sea imbatible
ni evalúan cada actualización adaptativa posterior.

Las instalaciones nuevas y actualizadas usan un selector independiente para Maestro.
Se conservan los pesos e historiales anteriores y las actualizaciones aceptadas de Maestro.

Cada actualización entrena 12 épocas, guarda el paso entrenado con menor MSE
de validación y lo activa si cambian los pesos y el MSE no empeora más de un 3%
respecto al anterior. **Es un control de tolerancia, no una prueba de que gane
más.** Hace falta otra comparativa para afirmar que una actualización juega
mejor. Los pesos no cambian durante una partida. Código de
[entrenamiento](../games/shithead/training.py),
[entradas](../games/shithead/network_inventory.py) y
[aceptación de actualizaciones](../games/shithead/learning.py).

El umbral del 3 % compara el MSE de validación candidato con los **últimos pesos
aceptados** de Adaptativo, no con el último intento de entrenamiento, una partida
individual ni el porcentaje de victorias. Se requieren pesos distintos y
`MSE_nuevo <= 1,03 * MSE_activo`. Los pesos rechazados no se activan; las partidas
elegibles siguen disponibles para reentrenar. El modelo sigue siendo Estratega.

## Nombre de la arquitectura e ideas futuras para PC

Estratega es un **perceptrón multicapa (MLP)**: una red hacia delante con
78 entradas, una capa oculta de 32 unidades tanh y una salida lineal por jugada
legal. Base también es una MLP, con 52 entradas. El entrenamiento actual ajusta
puntuaciones a resultados descontados de partidas mediante MSE y Adam, en NumPy.
DQN, PPO y DQfD son algoritmos de aprendizaje, no arquitecturas; pueden utilizar
una MLP internamente. Este proyecto no implementa ninguno de esos algoritmos.

Como ideas futuras **solo para experimentar en PC**, se podría comparar una MLP
más ancha o con dos capas ocultas, manteniendo las entradas, historiales y
la evaluación. Probar DQN o aprendizaje con demostraciones cambiaría además el
procedimiento de entrenamiento y requeriría experimentos separados. Un dashboard
y validación cruzada por partidas podrían ayudar a estudiar los resultados.
La arquitectura y el entrenamiento actuales del móvil permanecen sin cambios.

## Lecturas para futuras pruebas en PC

Son lecturas relacionadas y posibles líneas futuras, no métodos implementados ni
pruebas de que nuestro reentrenamiento humano mejore el juego en Shithead.

Referencias: la [tesis de Singh sobre Briscola](https://thesis.unipd.it/handle/20.500.12608/45650)
estudia DQN/PPO para elegir cartas contra rivales aleatorios y de reglas. Hemos
verificado el planteamiento del resumen, no los resultados completos.
[Deep Q-learning from Demonstrations (Hester y otros, 2018)](https://arxiv.org/abs/1704.03732)
estudia demostraciones humanas en Atari, no cartas. Una referencia aporta el
contexto del juego y otra el del aprendizaje con experiencia humana; ninguna
demuestra nuestra hipótesis en Shithead. Nuestro entrenamiento NumPy no implementa
DQN, PPO ni DQfD.

Otra arquitectura que podría probarse, solo si resulta útil recordar turnos, es
[LSTM (Hochreiter y Schmidhuber, 1997)](https://pubmed.ncbi.nlm.nih.gov/9377276/):
una red recurrente que conserva información de secuencias. Requeriría entradas y
entrenamiento basados en secuencias de información observable. No tiene por qué
superar a nuestra MLP y no se plantea para la versión móvil actual. Primero se
pueden comparar MLP más anchas o profundas; DQN/PPO/DQfD cambiarían el algoritmo
de aprendizaje, no designan por sí mismos una arquitectura.
