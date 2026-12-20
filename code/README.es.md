# Local Card Games

[English](README.md) · **Español**

La primera APK Android y sus instrucciones están descritas en
[android/README.md](android/README.md). Incluye el motor y la IA local.

En el paquete, haz doble clic en **Play** (Linux) o **Play.cmd** (Windows).
Shithead es el juego principal. Brisca queda como prototipo experimental para
futuras ampliaciones. Todo funciona localmente.

```text
decks/              Creación común de barajas
engine/             Barajado y comunicación local compartidos
games/
  brisca/           Reglas, red, entrenamiento y datos de brisca
  shithead/         Reglas, red, entrenamiento y datos de Shithead
interface/          Proyecto Godot, pantallas, imágenes y framework
docs/               Instrucciones y notas
```

Para abrir desde terminal, situado en esta carpeta:

```sh
godot --path interface
```

Shithead incluye baraja francesa de 52 cartas y española de 40/48. El botón
«Brisca / barajas» conserva el acceso a la brisca y al catálogo.

Antes de empezar puedes intercambiar cartas de mano y visibles. Pulsa una de cada
grupo y confirma con «Empezar partida». La red también prepara sus visibles y
aprende de esta fase.

Reglas nuevas: **7 → 7 o menos**; **8 → mismo jugador debe continuar con 8 o más**.
El 2, el 3 transparente y el 10 se pueden jugar siempre. Sin continuación válida, se recoge el montón.
En española, la sota (10) quema. La española de 40 cartas no tiene ochos.

Las partidas completas entrenan una versión nueva de la red en segundo plano.
No se cambia el modelo durante una partida. No hay servidor ni API remota.

Más detalles: [Shithead](docs/shithead.md), [interfaz](docs/interface.md).

El selector **Variante** permite retirar automáticamente cuatro iguales de la mano,
sin gastar turno ni barrer el montón. En mesa, cuatro consecutivas del mismo valor
aportadas por ambos jugadores barren (1+3, 2+2, 1+2+1, etc.). Se conserva la opción
Clásica. Ambas modalidades están incluidas en el entrenamiento local.
