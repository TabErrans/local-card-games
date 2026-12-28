# Pending improvements

## Forma de trabajo

Recoger aquí los ajustes pequeños mientras se prueba el juego. Agruparlos en una
actualización cuando haya suficientes cambios y el usuario decida prepararla.
Anotar una mejora no implica implementarla ni generar una APK inmediatamente.

## 0.5.3 · Calidad del código y pruebas

- [ ] Activar `-Wall -Wextra` al compilar el lanzador de Linux con GCC en
  `code/tools/package.py`. Revisar los avisos y corregir los problemas detectados.
- [ ] Añadir un linter de Python a la integración continua y documentar cómo
  ejecutarlo en local. Corregir los avisos o justificar las excepciones.
- [ ] Ampliar las pruebas de Python en `decks`, `engine` y `games`. Objetivos
  orientativos de cobertura: del 65,7 % al 85 % de sentencias y del 56,4 % al
  80 % de ramas.
- [ ] Automatizar la medición de cobertura en CI y publicar una insignia en
  GitHub que indique qué código se mide.

## Pendientes

- [x] **Mostrar la carta oculta de la IA antes de recoger el montón.**
  - Problema observado: si la IA revela una carta oculta que no puede jugar y
    recoge el montón, la transición es tan rápida que el jugador no ve la carta.
  - Comportamiento esperado: mostrar primero la carta revelada boca arriba en la
    mesa, dejar tiempo para reconocerla y después mostrar la recogida del montón,
    incluida esa carta. Como ocurriría en una partida física.
  - Mantener la resolución automática y las reglas actuales; el cambio es visual.
    La pausa no debe permitir nuevas jugadas durante esa resolución ni duplicar
    acciones en el historial o en los datos de entrenamiento.
  - Pausa implementada de 1,6 segundos; ajustable tras probar en el teléfono.
  - Comprobación: ver una revelación fallida de la IA en la fase de ocultas y
    reconocer la carta antes de que pase a su mano junto al montón.

- [x] **Cerrar el menú al pulsar fuera o volver a pulsar su botón.**
  - Con el menú abierto, un clic o toque fuera del panel debe cerrarlo.
  - El botón Menú debe alternar entre abrir y cerrar el panel.
  - El toque que cierra el menú no debe seleccionar ni jugar una carta situada
    debajo. Comprobar ambos gestos en PC y móvil.

- [x] **Menú móvil más legible y fácil de tocar.**
  - Aumentar el tamaño de letra, la altura de los botones y las zonas táctiles.
  - Separar las opciones para evitar pulsaciones accidentales con dedos grandes.
  - Mantener el desplazamiento del menú para acceder a todas las opciones sin
    reducir el texto para que quepan. Comprobarlo en el Pixel 7 en vertical.

- [x] **Estadísticas del jugador.**
  - Mostrar partidas ganadas y perdidas a partir del historial local.
  - Contabilizar las tablas/bloqueos por separado; no tratarlos como derrotas.
  - No contar partidas sin terminar como resultados definitivos.
  - Indicar si las cifras corresponden únicamente al historial conservado, para
    no presentarlas como un total completo cuando haya dejado de guardarse.

- [x] **Exportar historial para compartir y entrenar (“Share to train”).**
  - Generar un archivo local con las partidas guardadas, utilizable para llevarlas
    al PC y preparar entrenamiento allí.
  - Conservar semillas, movimientos, reglas, variantes, baraja, resultado y la
    identificación exacta del modelo rival; incluir una versión del formato.
  - Permitir guardar el archivo y, si el usuario lo elige, abrir el selector de
    compartir de Android. El usuario decide el destino o cancela el envío.
  - Sin subidas automáticas, servicios remotos ni API añadida al juego. Exportar
    no debe borrar el historial ni iniciar un entrenamiento.
  - Documentar el formato y comprobar que las partidas exportadas pueden leerse
    y reconstruirse en el PC sin perder su identificación de modelo y reglas.
  - La importación debe respetar el filtro de entrenamiento vigente y evitar
    duplicados; compartir datos no los hace automáticamente elegibles.

## Estado

Implementadas para 0.4.0. Pruebas automáticas de motor, importación/exportación, menú y transición visual superadas. Pendiente comprobar tacto y selector Compartir en el Pixel 7 real.
