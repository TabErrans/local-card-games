# Actualizar sin perder tus partidas

[English](updates.md) · **Español**

**Android:** abre la nueva APK de distribución y elige Actualizar. Mantén instalada
la aplicación anterior: desinstalarla o borrar su almacenamiento elimina los datos
locales. La APK nueva debe conservar el identificador y certificado de firma, y
subir el número de versión. Las APK locales 0.3.0 y 0.4.0 están comprobadas:
ambas usan `org.localcards.play`, el mismo certificado y versiones internas 3 y 4.

La **app de CI** tiene otro identificador y no actualiza la aplicación habitual.
El CI instala una versión anterior de prueba, guarda un historial sintético,
pesos propios, ajustes y una partida actual, y después actualiza mediante
`adb install -r`. Comprueba que se conservan esos datos y se renueva el código
Python incluido. Esto verifica el mecanismo de actualización; la versión anterior
de prueba se construye con el código actual, no es la APK ARM64 histórica 0.3.0.
Probar esa actualización exacta en el teléfono real sigue siendo una comprobación
distinta.

**Windows/Linux:** cierra el juego y extrae el paquete nuevo en la misma carpeta
`LocalCards`, reemplazando los archivos del programa. Conserva `code/.runtime`,
los datos personales y las carpetas de modelos aprendidos. El ZIP de distribución
no contiene historial personal ni checkpoints aprendidos. Abre otra vez **Play**
/ **Play.cmd**: los recursos modificados de Godot se reimportan automáticamente.
Extraer en otra carpeta crea una instalación separada de motor y datos; no migra
la anterior.

El CI de escritorio comprueba la sustitución en la misma carpeta y una segunda
ejecución del instalador. Verifica que siguen iguales el historial sintético,
los pesos propios, el modelo activo, el límite de almacenamiento, las exportaciones,
el idioma y la partida guardada.

No hay un actualizador automático en segundo plano: las actualizaciones se
instalan manualmente y el juego no descarga versiones durante las partidas.
Estas pruebas no garantizan cualquier cambio futuro de reglas o formato de datos.
