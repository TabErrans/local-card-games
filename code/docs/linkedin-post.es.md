# Borrador para LinkedIn

He publicado Local Card Games: un juego de Shithead para Android y ordenador,
con una red neuronal local contra la que jugar. Sin cuentas ni servicios de IA
remotos durante las partidas.

La parte experimental es Adaptive: utiliza el modelo Estratega y reentrena sus
pesos con las partidas humanas guardadas. La pregunta es sencilla: ¿esa
experiencia mejora su forma de jugar?

Todavía no doy la respuesta por demostrada. La aplicación comprueba el error de
validación antes de aceptar nuevos pesos, pero eso no garantiza más victorias.
El siguiente paso será estudiar los historiales en PC y comparar resultados con
los pesos de referencia, manteniendo el móvil sencillo para jugar.

Se pueden exportar las partidas voluntariamente para ese análisis. El proyecto
es código abierto, GPL-3.0, y el README explica cómo instalarlo y contribuir.

Repositorio y APK: https://github.com/TabErrans/local-card-games

#OpenSource #MachineLearning #Godot #Python #Android
