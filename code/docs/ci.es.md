# Instalación y CI

[English](ci.md) · **Español**

Los ZIP de escritorio se generan con `python tools/package.py --platform linux`
o `--platform windows` desde `code/`. El paquete Linux requiere un compilador C
al **construirlo**, no al instalarlo. Ambos paquetes requieren Python 3.11+ en el
equipo de destino; en Linux también debe estar disponible el módulo `venv`.
No es necesario instalar Godot ni NumPy previamente. La descarga de Godot se
comprueba contra la suma publicada por su distribución oficial.

GitHub Actions prepara tres comprobaciones:

- **Linux y Windows nativos:** extraer el ZIP en una carpeta temporal con espacios,
  ejecutar el instalador, probar el motor y las escenas, y abrir el mismo lanzador
  del doble clic en modo sin ventana. No sustituye una prueba manual de la interfaz.
- **Android:** construir para ARM64 y x86_64; instalar en un emulador con KVM,
  abrir el juego con Python/NumPy integrados, capturar la pantalla y volver a abrirlo.
  El emulador utiliza 2 núcleos, 2,5 GiB de RAM y una partición de datos de 6 GiB.
  Se elimina .NET, que no se usa, del runner desechable de GitHub para liberar
  espacio. No se ejecuta ni se elimina nada en el PC del desarrollador.
  Se usa ANGLE/SwiftShader (`swangle`) para dibujar. La prueba rechaza errores
  de Godot y capturas vacías u ocultas, comprobando que aparecen el tapete y las
  cartas. Pillow se usa solo para esa comprobación de imagen en CI.
  [Opciones gráficas de Android](https://developer.android.com/studio/run/emulator-acceleration).

Los trabajos tienen límite de tiempo y conservan sus paquetes y registros 7 días.
El repositorio privado puede consumir la cuota de Actions del propietario;
no se configura facturación ni se habilita gasto adicional desde este proyecto.

La APK de CI se llama **Cartas locales · CI** y tiene otro identificador: se instala
como aplicación de pruebas separada. No actualiza la aplicación habitual.
Las APK de distribución deben conservar la clave privada original para actualizar
la aplicación y mantener sus datos. Esa clave nunca se incluye en Git ni en CI.

Antes de publicar una versión, comprobar el estado real de los trabajos de CI.
La existencia del archivo de configuración no significa que las pruebas hayan pasado.

Para verificar un ZIP localmente: `python tools/ci_desktop.py dist/ARCHIVO.zip`.
El código de este repositorio no incluye partidas personales, exportaciones,
claves de firma ni los entornos instalados. Incluye un modelo inicial congelado;
instalar de nuevo no reemplaza el modelo activo de una instalación existente.
