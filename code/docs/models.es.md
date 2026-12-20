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
| Adaptativo | 78 → 32 → 1 | Continúa aprendiendo del linaje seleccionado |

El motor proporciona las acciones legales. La red puntúa cada acción con la
mano propia y la información observable: tamaños de manos, montón, cartas por
robar y fase. No ve las identidades de las cartas ocultas del rival. Se elige
la mayor puntuación; estos valores **no son probabilidades**. Brisca tiene otra
red NumPy que predice puntos netos de la próxima baza, no esta política de Shithead.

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

Las instalaciones nuevas empiezan con `taberrans_v1.npz`, una copia congelada
de un descendiente del linaje seleccionado tras aprender de partidas humanas.
Las instalaciones existentes conservan sus propios pesos activos. El aprendizaje
local utiliza partidas elegibles contra el linaje seleccionado y conserva las
antiguas archivadas. Las jugadas de ambos participantes generan ejemplos.

Cada actualización entrena 12 épocas, guarda el paso entrenado con menor MSE
de validación y lo activa si cambian los pesos y el MSE no empeora más de un 3%
respecto al anterior. **Es un control de tolerancia, no una prueba de que gane
más.** Hace falta otra comparativa para afirmar que una actualización juega
mejor. Los pesos no cambian durante una partida. Código de
[entrenamiento](../games/shithead/training.py),
[entradas](../games/shithead/network_inventory.py) y
[aceptación de actualizaciones](../games/shithead/learning.py).
