# Motor de brisca

`brisca.py` define cartas, puntos, fuerza, reparto, turnos y resolución de bazas.
No depende de la interfaz ni decide las jugadas. `demo.py` conecta dos agentes
aleatorios como ejemplo, sin modelos de IA ni dependencias externas.

Ejecutar desde la carpeta del proyecto:

```sh
python3 -m games.brisca.demo
python3 -m unittest decks.test_deck games.brisca.test_rules
```

Para leer el código, empezar por `Palo`, `Figura` y `Carta`; después
`gana_segunda` y `Partida.jugar`. Puntos y fuerza son conceptos distintos:
el tres vale diez puntos, pero el as tiene mayor fuerza y lo gana.

Un agente recibe `partida.observar(jugador)` y devuelve una carta de su mano.
El controlador pasa esa carta a `partida.jugar(jugador, carta)`. Las observaciones
son inmutables y no incluyen cartas rivales ni el orden del mazo. Esto es una
separación de responsabilidades, no un aislamiento frente a código malicioso.

El HTML original se conserva como prototipo independiente: todavía no está
conectado a este motor. No abrir el HTML esperando ejecutar Python.
