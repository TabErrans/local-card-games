# Jugar contra la red, en local

Abrir el proyecto Godot y pulsar «Jugar contra la red». Tu mano está abajo: pulsa
una carta para jugarla. El rival responde automáticamente y mantiene su mano oculta.
«Nueva partida» reinicia la partida actual; una partida incompleta no se guarda.
Las partidas terminadas se guardan en `partidas_humanas/` como ejemplos futuros.
No se reentrena automáticamente mientras juegas.

## Qué decide cada jugador

- La reproducción original (`games/brisca/export.py`) y la demo de terminal usan
  `random.choice`: ambos jugadores eligen al azar entre cartas válidas.
- `games/brisca/training.py`, función `basico`: estrategia de comparación, intenta
  ganar la baza con la carta de menor coste o descarta una barata.
- El modo humano usa `games/brisca/network.py` y los pesos de `games/brisca/modelo_10000.npz`.

## Entrenamiento realizado

Red NumPy 12 entradas → 32 neuronas tanh → 1 salida, 449 parámetros.
Datos: 10.000 partidas simuladas de jugadores aleatorios, 400.000 ejemplos.
Separación por partidas: 500 de validación y 300 por cada rival de evaluación,
con semillas distintas. Ambos puestos se alternan en la evaluación.

La red estima los puntos netos de la próxima baza para cada carta válida;
elige la de mayor estimación. No aprende a maximizar el resultado completo de
la partida ni implementa búsqueda, memoria de cartas o faroles. Entradas:
puntos/fuerza/triunfo de la carta candidata, carta visible de salida, si gana,
tamaño del mazo y resúmenes de la mano propia. No ve cartas rivales ni el orden
del mazo. Los resultados posteriores solo se usan como etiquetas de entrenamiento.

El MSE de validación bajó de 0,25666 a aproximadamente 0,0535 (puntos divididos
por 22). Se conserva la época con menor error. Evaluación independiente:
244 victorias y 2 empates en 300 contra el aleatorio; 93 victorias y 7 empates
en 300 contra el básico. Puntos medios: 76,88 y 53,28 sobre 120, respectivamente.
Estas cifras no son porcentajes. La red sigue siendo inferior al básico.
Historial completo: `games/brisca/modelo_10000.json`.

Repetir con un nombre de salida nuevo (no sobrescribe modelos existentes):

```sh
OPENBLAS_NUM_THREADS=1 python3 -m games.brisca.training --partidas 10000 --modelo motor/otro_modelo.npz
```

## Conexión local

Godot ejecuta exclusivamente `python3 games/brisca/bridge.py` mediante `OS.execute`,
pasando un argumento de datos JSON codificado en base64 para conservar las comillas.
Python devuelve el estado por salida estándar. No hay shell en nuestro código,
servidor, sockets, HTTP, APIs remotas, claves ni consumo de tokens al jugar.
El proceso local carga NumPy y el archivo de pesos con `allow_pickle=False`.

La revisión del framework en `interface/CREDITS.md` se refiere al código de terceros.
Nuestro nuevo adaptador `interface/scripts/brisca_player.gd` sí inicia este proceso Python local,
necesario para mantener un único motor de reglas en Python.
