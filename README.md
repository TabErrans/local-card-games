# Cartas locales · TabErrans

Juega contra una IA local, sin cuentas ni conexión durante las partidas.
Incluye Shithead, Brisca, barajas francesa y española, y español e inglés.

![Partida de Shithead en vista móvil](code/docs/images/mobile-game.png)

## Abrir y jugar

Descarga y descomprime el paquete de tu plataforma en una carpeta propia:

- **Linux:** doble clic en **Play**.
- **Windows:** doble clic en **Play.cmd**.
- **Android:** instala la APK y abre **Cartas locales**.

En PC necesitas Python 3.11 o posterior. El primer inicio permite elegir idioma
e instalar lo que falte: Godot y NumPy. Esa instalación necesita Internet;
después puedes jugar sin conexión. La APK ya incluye sus dependencias.

La IA viene entrenada. Tus partidas se guardan localmente, con un límite de
almacenamiento configurable. En **Menú** puedes ver estadísticas y exportar el
historial; tú decides si compartes el archivo y con quién.

El código está en `code/`. [Instalación y pruebas](code/docs/ci.md) ·
[Exportar partidas](code/docs/history-transfer.md) ·
[Créditos de las cartas y del framework](code/interface/CREDITS.md).
