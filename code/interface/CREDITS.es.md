# Recursos y revisión

[English](CREDITS.md) · **Español**

- Framework: https://github.com/chun92/card-framework, versión declarada 1.4.0,
  Hyunjoon Park, licencia MIT conservada en addons/card-framework/LICENSE.
  Copia del archivo ZIP de la rama main descargado durante esta sesión.
  Se reutilizan Card, CardContainer, CardManager y su lógica de movimiento.
  No se ha ejecutado ningún instalador ni descargador del repositorio.
- Baraja española: https://github.com/gjenkins20/spanish-playing-cards-svg,
  ilustraciones originales de Basquetteur (Wikimedia Commons), vectorización
  publicada por gjenkins20, CC BY-SA 3.0. SVG sin modificaciones.
  Licencia: https://creativecommons.org/licenses/by-sa/3.0/
  README original conservado en assets/spanish/README.md.
- Baraja francesa: imágenes sencillas generadas localmente para este prototipo,
  con símbolos y letras renderizados mediante DejaVu Sans. No son las imágenes
  de Kenney (esa descarga falló).

Revisión estática realizada de los scripts y escenas incluidos del framework:
no se encontraron llamadas de red, descargas, ejecución de procesos, carga de
bibliotecas nativas ni escritura de archivos. JsonCardFactory lee JSON e imágenes
locales desde rutas configuradas; este visor usa rutas fijas de su propio proyecto.
Los SVG españoles se analizaron y no contenían scripts, foreignObject, imágenes
externas ni referencias href a recursos externos. Esto no es una auditoría formal
ni una garantía absoluta de ausencia de defectos.

El juego utiliza recursos incluidos y no consulta GitHub durante las partidas.
El instalador de escritorio puede descargar dependencias que falten durante la
configuración inicial.
