# Interfaz actual

El programa es el proyecto Godot de `interface/`. Inicio de doble clic:
`Play Cards.desktop` en el escritorio o en la raíz del proyecto; también aparece
como «Juegos de cartas» en el menú de aplicaciones de GNOME.

El lanzador usa el Godot ya instalado (`/usr/bin/godot`) y abre el proyecto local.
Python y NumPy, también instalados, ejecutan los motores y las redes. No requiere
conexión a Internet, claves ni servicios externos. No es un paquete independiente
para otros ordenadores: el acceso directo apunta a esta ubicación del proyecto.

- `interface/project.godot`: proyecto.
- `interface/scenes/`: escenas de juegos.
- `interface/scripts/`: presentación y controles.
- `interface/assets/`: imágenes española y francesa.
- `interface/addons/`: Card Framework revisado.
- `interface/tests/`: comprobaciones funcionales de interfaz.
- `interface/run_bridge.py`: entrada al proceso local compartido de `engine/`.

Los prototipos HTML y sus generadores se retiraron con autorización. No son
necesarios para jugar. La brisca, sus modelos y las barajas no se borraron.

Si había una partida abierta de Shithead con las reglas anteriores, la interfaz
la conserva en `user://archive/` y empieza una con las reglas nuevas. Las partidas
que ya usen las reglas nuevas se reanudan normalmente al volver a abrir el juego.
La carpeta `user://` es el directorio de datos de la aplicación de Godot; permanece
independiente de la reorganización del código.

La brisca sigue disponible desde «Brisca / barajas», con su modo humano, catálogo
y reproducción. Para la demo de terminal:

```sh
python3 -m games.brisca.demo
```

Pruebas:

```sh
OPENBLAS_NUM_THREADS=1 python3 -m unittest decks.test_deck games.brisca.test_rules games.shithead.test_rules games.shithead.test_special_rules games.shithead.test_setup games.shithead.test_learning
godot --headless --path interface --script tests/test_shithead.gd --quit-after 600
godot --headless --path interface --script tests/test_brisca.gd --quit-after 600
```

## Mesa simplificada de Shithead

«Menú» reúne Nueva partida, juego, baraja, variante, Reglas y Developer.
El mazo se representa con una carta boca abajo y el número que queda por robar.
«Mostrar mazo y cartas por robar» oculta o muestra ambos; se recuerda la preferencia.
Es un indicador: el robo sigue siendo automático según las reglas.
El estado y los resultados del aprendizaje están en Developer → Entrenamiento,
con actualización mientras el entrenamiento local está en marcha.

La mano de Shithead se ordena visualmente de menor a mayor, con el as al final.
Las cartas iguales forman grupos con 28 píxeles de separación; cada carta conserva
una franja seleccionable. Los grupos saltan completos a la siguiente fila cuando
no caben. Ordenar la vista no cambia los identificadores, el reparto ni el motor.
