# Instalación con Play

En Linux x86-64, extrae el paquete completo y abre **Play** con doble clic.
Mantén la carpeta `code` junto al ejecutable. Elige Español o English, pulsa
Instalar y, cuando termine, Jugar. Incluye la red ya entrenada.

Requiere Python 3.11+ con venv/ensurepip y un escritorio Linux con sus bibliotecas
gráficas habituales. Si no encuentra Godot, descarga la versión oficial 4.5.1,
verifica su suma SHA-512 e importa los recursos antes de abrir la primera ventana.
La instalación prepara NumPy en un entorno local. Necesita Internet para esas
primeras descargas; jugar y entrenar posteriormente funcionan en local.

Probado en Fedora 43 con escritorio virtual, Python 3.14.10, sin Godot ni NumPy
al principio. Se verificaron los botones de idioma, Instalar, Jugar y una partida
con respuesta de la IA. La prueba detectó y corrigió la importación inicial.

Límites aplicados: 4 GiB de RAM, sin swap adicional, 2 CPU. Pico del contenedor
incluyendo preparación e importación: 1,79 GiB. Juego instalado: 374 MiB.
Capa escribible del contenedor: unos 798 MiB. No hubo cuota dura de disco:
el host btrfs no admite overlay.size; se comprobó el uso durante la prueba.
El contenedor quedó parado. Capturas y medidas: `reports/clean-play-20261220/`.

Esta prueba valida Linux x86-64. No valida Windows, macOS, iOS ni Android.
