# Historial local y entrenamiento

[English](history-transfer.md) · **Español**

**Menú → Exportar historial** crea un JSON local. En Android se puede guardar una
copia mediante el selector del sistema o abrir Compartir. No se envía nada hasta
que el jugador elige un destino; también puede cancelar. En PC se puede guardar
una copia en la carpeta elegida.

El formato `local-cards-history`, versión 1, conserva semillas, movimientos,
baraja, variante, versión de reglas, resultado e identificación del modelo rival.
Las estadísticas cuentan solo las partidas terminadas del historial conservado;
las tablas se cuentan aparte. No son un contador permanente de todas las partidas
si se han eliminado registros o se ha alcanzado el límite de almacenamiento.

Desde `code/`, usando el Python de la instalación:

```sh
python -m games.shithead.transfer import /ruta/al/historial.json
python -m games.shithead.transfer stats
```

La importación valida y reconstruye las partidas antes de escribirlas, evita
duplicados y respeta el límite del historial. No cambia pesos ni inicia entrenamiento.
El filtro de entrenamiento sigue vigente: importar una partida contra un modelo
desconocido no la hace elegible automáticamente. Para mantener la selección de
partidas contra el mejor modelo, también debe conocerse su identidad y linaje local.

Los archivos exportados son copias independientes: no se borran con el historial
ni están incluidos en su límite. Pueden contener tus decisiones y resultados;
comparte únicamente las copias que quieras entregar.

El formato actual es la versión 2, con campos en inglés. La importación acepta
las versiones 1 y 2, conservando los identificadores para evitar duplicados.

## Exportar y aportar paso a paso

![Export history](images/history-export-es.png)

Ventana real de exportación en PC, con datos de ejemplo (12 partidas). En Android aparece además **Compartir…**, que abre el selector del sistema.

1. Termina la partida y abre **Menú → Exportar historial**.
2. Comprueba el número de partidas de la ventana del historial.
3. Pulsa **Guardar copia…** y elige una carpeta. En Android también puedes
   usar **Compartir…** y elegir cómo pasar el archivo al PC.
4. Revisa el JSON antes de compartirlo. Conserva el original para importarlo;
   modificar sus campos puede invalidar las comprobaciones de identidad.
5. Opcionalmente comprime el JSON en un ZIP y adjúntalo a una
   [incidencia de aportación de historiales](https://github.com/TabErrans/local-card-games/issues/new)
   titulada “Training history contribution”. Indica que permites su uso para
   entrenar y evaluar el proyecto. No incluyas archivos ajenos al historial.
   No se sube nada ni se incorpora al entrenamiento automáticamente.

La exportación selecciona registros de juego, no credenciales ni archivos de pesos.
Incluye fechas, semillas, cartas iniciales, acciones, resultados e identificadores
de pesos del rival. Pueden vincular partidas entre sí; además, la aportación pública
queda vinculada a tu cuenta de GitHub. No se garantiza anonimato completo.
La importación conserva los filtros de elegibilidad del entrenamiento.
