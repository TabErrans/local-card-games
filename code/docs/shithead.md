# Shithead — preparación inicial y reglas del 7 y del 8

## Inicio y barajas

Doble clic en «Jugar» en el escritorio. El selector permite francesa
(52 cartas), española (40) y española (48). En la española la sota es el 10 y
quema el montón. La española de 40 cartas no incluye ochos.

Dos jugadores: tres cartas ocultas, tres visibles y tres en mano. Antes de empezar,
pulsa una carta de tu mano y una visible para intercambiarlas. Puedes repetirlo
cuantas veces quieras y también mantener el reparto original. Confirma con
«Empezar partida». La red elige sus visibles después y se comparan las manos finales ordenadas de menor a mayor. Empieza la combinación
menor (4-4-4 < 4-4-5 < 4-5-6), colocando 2 y 3 al final. Los empates exactos
se sortean de forma reproducible. Quien empieza puede abrir con cualquier jugada legal. Las ocultas nunca se ven ni se intercambian.

La preparación se registra como la elección final de tres visibles entre tus seis
cartas conocidas (20 posibilidades). Los cambios de prueba no son jugadas: se
aplican al confirmar. Esta elección se incluye en el aprendizaje de la partida.
Gana quien se queda sin cartas.

## Reglas

- Normalmente se juega una o varias cartas iguales que igualen o superen el montón.
- As alto. El 2 se juega siempre y reinicia el valor.
- El 3 se juega siempre y es transparente: conserva el valor efectivo anterior,
  sin repetir sus efectos de turno. Sobre un montón vacío permite cualquier valor.
  Una cadena de tres conserva el último valor distinto de tres. Cuatro tres físicos queman.
- El 10 se juega siempre, quema el montón y permite repetir turno.
- Cuatro cartas iguales consecutivas también queman y permiten repetir.
- **Sobre un 7 se puede jugar 7 o menos**, incluido otro 7. El 2, el 3 y el 10 se pueden jugar siempre.
- **El 8 obliga a continuar al mismo jugador**, con otro 8 o una carta mayor, o con 2/3/10.
  Si no hay continuación válida entre las cartas disponibles, se recoge automáticamente
  el montón, incluido el ocho, y se pasa el turno. Ejemplo sin mazo: 6, 6, 8 → juegas
  el 8 → no puedes seguir → recoges.
- Se mantiene el robo hasta tres antes del turno adicional: una carta recién robada
  puede permitir continuar. Cuatro ochos queman antes de aplicar esta obligación.
  Si el ocho era tu última carta de todo el juego, ganas.
- Sin mano ni mazo se usan las visibles; después las ocultas a ciegas. Una oculta
  inválida obliga a recoger, incluso si es la última.

Pulsa cartas del mismo valor y «Jugar selección». Para recoger mientras juegas
visibles, selecciona una visible que recogerás junto con el montón. Las ocultas
se seleccionan por posición sin revelar su valor antes de jugar.

## Aprendizaje local

Modelo inicial nuevo: `games/shithead/models/initial_v6.npz`, entrenado con 10.000
partidas completas de las tres barajas, 349.896 ejemplos y 500 partidas separadas
de validación. Se entrenaron 40 épocas; las actualizaciones humanas usan 12.
La red NumPy tiene 52 entradas, 32 neuronas ocultas y una salida por acción candidata.
No ve cartas ocultas ni el orden del mazo. Se conservaron los 20.000 ejemplos de preparación (dos por partida), además de
las jugadas muestreadas. Las entradas adicionales describen qué valores de cartas
quedan en mano y cuáles quedan visibles para cada opción. La etiqueta combina el resultado final
con el progreso al desprenderse de cartas, descontado por turnos.

MSE de validación: 0,67719 inicial y un mínimo de 0,45699 en la época 39 (pesos guardados). No se afirma convergencia
definitiva. Evaluación en 100 partidas por rival: 65 victorias, 35 derrotas y 0 truncadas frente
a aleatorio; 33 victorias, 62 derrotas y 5 truncadas frente a la estrategia básica.
Las truncadas alcanzaron 1.200 jugadas; no se cuentan como victorias. La interfaz
no impone ese límite. La red sigue siendo un rival sencillo.

Cada partida COMPLETA se guarda en `games/shithead/data/seven-inclusive-v6/matches/`.
Después se inicia un proceso local que reconstruye tus partidas, mezcla un 25 % de
experiencia humana con experiencia simulada, ajusta la red anterior y valida el
resultado. Guarda una versión nueva sin borrar los modelos anteriores y la activa
solo si cambia y cumple la validación. El modelo de una partida queda fijado al
empezarla. Las partidas incompletas se guardan para continuar, pero no entrenan.

Los juegos anteriores con reglas `base-v1`, `seven-eight-v2` `initial-swap-v3` , `transparent-start-v4` o `four-in-hand-v5`, sus datos y sus modelos se conservan,
pero no se mezclan con el entrenamiento de estas nuevas reglas. Los motores anteriores están en `games/shithead/rules_v1.py` y
`games/shithead/rules_v2.py` y `games/shithead/rules_v3.py` y `games/shithead/rules_v4.py` para reproducir partidas históricas.

El estado de aprendizaje se muestra en pantalla. Registros y estado:
`games/shithead/data/seven-inclusive-v6/`. Modelos nuevos e informes:
`games/shithead/models/seven-inclusive-v6/`. El modelo original nunca se sobrescribe.
Si el entrenamiento falla, los datos quedan guardados. Reintento manual:

```sh
OPENBLAS_NUM_THREADS=1 python3 -m games.shithead.learning
```

Aprender de una partida no garantiza jugar mejor. La activación se basa en error
predictivo de validación, no en una garantía de mejora contra humanos.

## Organización

`decks/deck.py` crea las barajas comunes; `engine/` contiene barajado y conexión
por procesos locales; `games/shithead/rules.py` define estas reglas. `network.py`,
`training.py`, `dataset.py` y `learning.py` implementan la red y su aprendizaje.
`interface/` contiene Godot y las imágenes. Los motores de cada juego tienen reglas
propias; comparten las utilidades, no una única lógica de turnos.

No se usan servidores, sockets, APIs, modelos remotos ni tokens durante el juego
o el entrenamiento. Godot y Python se comunican mediante procesos locales y datos
por salida estándar. Créditos del framework e imágenes: `interface/CREDITS.md`.

## Ventana Developer

El botón «Developer» pausa al rival y abre una ventana con las manos del reparto,
las visibles iniciales, las manos tras confirmar intercambios y las manos actuales.
Explica quién empieza y por qué. No revela el orden del mazo ni las cartas boca abajo.

La pestaña de decisiones permite seleccionar cada elección de la red, incluida la
preparación: muestra su mano en ese momento, el montón, su valor efectivo y las
alternativas legales con su puntuación calculada por el modelo fijado para esa partida.
Marca la jugada registrada, la de mayor valor y las recogidas descartadas por el
filtro de no recoger voluntariamente. Las puntuaciones no son probabilidades.
La vista de inspección no se pasa a la red: esta sigue sin conocer tu mano.
Al cerrar la ventana se reanuda el rival.

## Variante de cuatro iguales en mano

El selector encima de las cartas del rival permite elegir Clásica o Variante.
Cambiarlo inicia una partida nueva tras confirmarlo. La elección se guarda para
reanudar y reconstruir el entrenamiento. La modalidad clásica conserva sus reglas.

En la variante, cuatro cartas iguales en una mano salen automáticamente del juego,
sin gastar turno y sin barrer ni modificar el montón. No se juegan sobre la mesa:
por eso esta retirada automática es independiente del valor que haya en el montón.
Si recoges y juntas las cuatro, también se retiran. Se repone hasta tres cartas
si queda mazo; si ya no quedan cartas propias, ganas. Developer registra la retirada.

Para barrer la mesa deben quedar cuatro cartas consecutivas del mismo valor,
aportadas por ambos jugadores: 1+3, 2+2, 3+1, 1+2+1 o 1+1+1+1. Cada jugada debe
ser legal: cuatro seises no se pueden jugar sobre un nueve en la modalidad clásica;
sobre un siete sí se permite el seis. Las cartas intercaladas de otro valor rompen
la secuencia física. El diez conserva su efecto propio de barrer.

El nuevo modelo se entrenó con ambas modalidades y las tres barajas, 10.000 partidas
completas y 40 épocas. Una entrada identifica la variante. Cada partida humana
se reproduce con su propia variante al entrenar; los descartes son consecuencias
automáticas del motor, no decisiones inventadas para la red. Los modelos y datos
anteriores siguen conservados.

La versión actual permite siete sobre siete en ambas modalidades. Los modelos y
partidas anteriores conservan sus reglas históricas; la experiencia nueva usa
`seven-inclusive-v6`. La regla corregida está incluida en las simulaciones y
en el aprendizaje de tus partidas.

## Capacidad del historial

En Menú → Capacidad del historial (también en Developer → Historial):
Low: 10 MiB; Medium: 100 MiB, por defecto; High: 500 MiB.
El límite es de espacio, no de número fijo de partidas: su tamaño varía según
la duración. Cambiarlo no borra partidas ni cambia las reglas. Cuando no cabe una
partida nueva, se avisa y no se guarda ni se incorpora al aprendizaje; lo anterior
se conserva. Los modelos y las comparaciones ocupan espacio aparte.

## Jugada obligatoria y recogida automática

Con cualquier carta válida en la mano o entre las visibles, hay que jugar: no se
puede recoger voluntariamente. Al llegar un turno sin cartas válidas, el motor
recoge el montón y pasa el turno automáticamente. Con visibles, recoge también
la visible de menor valor (desempate por identificador). Las ocultas nunca se
inspeccionan para decidir: se elige una, se revela y se recoge si no es válida.
Los eventos automáticos quedan registrados y se reproducen al entrenar.

Reglas actuales: `automatic-pickup-v7`. Las anteriores se conservan en
`rules_v6.py`; sus partidas no se reinterpretan con la nueva regla. El modelo base
v6 sigue siendo utilizable: su política ya evitaba recoger voluntariamente.
La experiencia simulada para aprendizaje incremental se regeneró con las nuevas
reglas en `experience_v7.npz`, sin volver a entrenar todo el modelo base.

La mesa muestra las cartas visibles encima de las ocultas, con el reverso
asomando. La mano se ordena de menor a mayor, agrupando cartas iguales y con desplazamiento vertical.


La preparación usa un único botón inferior: «Colocar cartas» habilita los
intercambios entre mano y visibles; «Empezar» confirma la colocación. Los mensajes
de preparación no ocupan el centro de la mesa. El ejecutable de Python utilizado
se muestra en Developer, junto al estado de entrenamiento.

En Menú → Regla del tres se puede elegir la base transparente o la variante
«Copia valor y efecto». En esta última un tres sobre un ocho conserva el turno.
Para barrer cuatro iguales cuentan exclusivamente los valores impresos: un ocho
y tres treses no son cuatro ochos. La opción `three_mode` se guarda en cada partida
y se respeta en su reproducción, aprendizaje y comparación de redes; los registros
anteriores siguen usando la base transparente. Las comparaciones separan resultados
por variantes. `experience_three_modes.npz` contiene experiencia simulada de ambos
modos; no se ha sustituido ni reentrenado el modelo base en este cambio.


Reglas actuales: `blocked-faceup-v8`. Si no puede jugar desde las visibles,
el jugador recoge solo el montón; todas sus visibles permanecen en la mesa.
Las partidas v7 se conservan y reproducen con sus reglas originales. El nuevo
aprendizaje usa `experience_blocked_faceup.npz`, generado con esta corrección.

El aprendizaje incremental incluye partidas v6, v7 y v8, reconstruidas con su
motor original. Los informes guardan la procedencia y huella de cada partida.
Se mezclan ejemplos de ambos jugadores con experiencia simulada actual; el
candidato de 12 épocas se conserva aunque no pase la validación para activarse.


Experimento de inventario (`tools/experiment_inventory.py`): red separada de
78 entradas. Añade 13 cantidades por valor en la mano (o visibles al jugar desde
mesa) y otras 13 de las cartas conocidas conservadas tras la acción. No anticipa
robos, identidades ocultas ni retiradas automáticas. Parte del modelo base con los
pesos nuevos a cero, entrena 40 épocas con 2.000 partidas simuladas y los registros
humanos compatibles, y valida con otras 500. El contraste usa 1.000 partidas con
manos alternadas. Los modelos e informes quedan en `reports/inventory-*`; no se
activa en el juego. La comparación incluye entrenamiento adicional, por lo que no
aísla por sí sola el efecto causal de las nuevas entradas.


Menú → Dificultad ofrece Fácil · Base (modelo original fijo), Difícil · Estratega
(inventario de 78 entradas, checkpoint fijo `estratega_v1.npz`) y Adaptativo · tus
partidas (Estratega con aprendizaje incremental). Cambiar de nivel requiere empezar
una partida nueva; cada partida conserva el modelo que tenía al comenzar.
Developer → Modelos y versiones de pesos muestra el enfrentamiento Base–Estratega de
1.000 partidas, con porcentajes sobre las terminadas, sin convertirlo en Elo.
Las nuevas partidas se siguen guardando para aprendizaje adaptativo; los dos
niveles fijos no cambian de pesos automáticamente.


Adaptativo parte ahora de Estratega (78 entradas). El primer reentrenamiento
archiva el selector activo anterior y vuelve a incorporar las partidas compatibles
con su motor original y codificación de inventario. Usa `experience_inventory.npz`
como experiencia de apoyo y validación. Los checkpoints de 52 entradas y las
sesiones ya iniciadas siguen siendo reproducibles. Base y Estratega siguen fijos.
La validación de error filtra candidatos, pero no garantiza más victorias.


Bloqueo opcional por triple repetición: se cuenta la posición completa al terminar
cada acción (turno, manos, visibles, ocultas, orden de robo, montón, quemadas y
propietarios del montón). Desde la segunda aparición se muestra el contador y,
en la tercera, se habilita «Terminar en bloqueo». No basta repetir una carta.
Puede seguirse jugando. Reclamar guarda una acción `bloqueo` reproducible y un
resultado sin ganador; no se añade esa acción administrativa como decisión de la
red. El objetivo terminal vigente asigna −0,1 a ambos jugadores, sin premio
intermedio por cartas. Los límites de turnos no constituyen una reclamación.


La etapa humana actual usa `training_scope.root_model`: solo admite partidas cuyo
oponente sea el ganador de tablas −0,1 o un descendiente verificable mediante
`modelo_anterior`. El historial anterior permanece intacto para análisis. La
opción `human_only` evita mezclar experiencia simulada antigua en los ejemplos de
ajuste; se mantiene un conjunto separado de validación que no actualiza pesos.
Cada checkpoint nuevo conserva el identificador de etapa y las fuentes utilizadas.
Cambiar de etapa no borra los conocimientos de los pesos ya entrenados.
