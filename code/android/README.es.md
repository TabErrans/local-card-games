# Cartas locales · Android

[English](README.md) · **Español**

APK local para Android 7.0 o posterior, ARM de 64 bits. Incluye Godot 4.5.1,
Python 3.13, NumPy 1.26.2, las barajas y el modelo adaptativo seleccionado al
empaquetar. El teléfono no necesita instalar Python, Godot ni usar un servidor.

La APK ARM64 corresponde al Pixel 7 indicado por el usuario. No necesita Google
Play. Aún requiere una prueba en el dispositivo con GrapheneOS. Si se ha activado
el bloqueo opcional de carga dinámica desde almacenamiento, las extensiones
nativas de Python pueden provocar una notificación de bloqueo; revisa el aviso
concreto antes de cambiar ajustes. No hace falta desactivar protecciones globales.
Referencia: [protecciones de GrapheneOS](https://grapheneos.org/features).

## Instalar y jugar

Descarga la APK desde [Releases](https://github.com/TabErrans/local-card-games/releases/tag/v0.5.2.1). La APK se puede descargar directamente; compilarla es opcional.

1. Copia `Cartas-locales-0.5.2.1.apk` al teléfono y ábrela.
2. Si Android lo pide, permite instalar desde la aplicación que abre el archivo.
3. Abre **Cartas locales**, elige Español o English y pulsa **Jugar**.

Shithead abre en vertical en Android, con cartas grandes y controles táctiles.
La mano se desplaza horizontalmente arrastrando a izquierda o derecha. Sus valores
quedan visibles y las cartas seleccionadas se levantan. El montón muestra solo la
última carta; al tocarlo se abre el contenido completo con su contador. Los mensajes
de jugadas se consultan en Developer, sin ocupar el centro de la mesa.
En Menú puedes seleccionar **Vista PC** o **Móvil · vertical**, también en el ordenador.
Brisca y el catálogo conservan su vista horizontal; al volver a Shithead se recupera
la vista elegida. Las partidas y los modelos aprendidos se guardan
en el almacenamiento privado de la aplicación. Esta primera versión no importa
ni sincroniza el historial del ordenador. Incluye sus pesos entrenados.

El historial empieza en **Low (10 MB)** y permite Medium (100 MB) y High (500 MB).
Cuando alcanza el límite deja de guardar nuevas partidas: no borra las anteriores.
Cada partida identifica exactamente el modelo rival. Solo las partidas contra el
modelo adaptativo incluido y sus sucesores entran en su aprendizaje.

El entrenamiento usa un trabajador local mientras el proceso de la aplicación
está vivo; si Android lo termina, las partidas guardadas pendientes se vuelven a
procesar en el siguiente arranque. No hay un servicio de entrenamiento permanente.
El límite de historial limita las partidas; no es una cuota para toda la aplicación
ni para todos los checkpoints de modelos.

Actualiza instalando una APK con la misma firma, sin desinstalar. Borrar los datos
de la aplicación o desinstalarla puede eliminar el historial y los modelos locales.

## Compilar

Herramientas: JDK 21, Gradle Wrapper 9.6.1, Android SDK plataforma 36/build-tools 36.0.0,
Python 3.13 y Godot 4.5.1. AGP 9.5.3 y Chaquopy 17.2.0 quedan fijados en Gradle.
La primera compilación descarga dependencias; la aplicación instalada no solicita
permiso de Internet.

Desde `code/`, con esas herramientas disponibles:

Para una clave nueva, genera una contraseña única de al menos 16 caracteres
en un gestor de contraseñas. Guárdala separada de la clave. En Bash, ejecuta
`read -rs -p 'Contraseña de firma: ' CARDS_SIGN_PASSWORD` y después
`export CARDS_SIGN_PASSWORD` antes de crear la clave o compilar versiones
firmadas. Al terminar, ejecuta `unset CARDS_SIGN_PASSWORD`. Si la variable
no está definida, se siguen admitiendo los archivos signing.properties anteriores.

```sh
python3 android/prepare.py /ruta/a/Godot_v4.5.1-stable_linux.x86_64
python3 android/create_signing_key.py
./android/gradlew -p android assemblePhoneRelease assembleEmulatorRelease
```

El script de firma busca `keytool` en PATH o JAVA_HOME.
Las APK quedan bajo `android/app/build/outputs/apk/`.
`phoneRelease` usa ARM64; `emulatorRelease` usa x86_64 y el mismo código.
No se incluyen partidas privadas, sesiones ni informes del ordenador.

**Conserva una copia privada de `android/.signing/`** para firmar actualizaciones.
La carpeta está excluida de Git y nunca debe publicarse con el código.

## Validación

```sh
OPENBLAS_NUM_THREADS=1 python3 -m unittest discover -s games/shithead -t .
OPENBLAS_NUM_THREADS=1 python3 android/test_runtime.py
godot --headless --path interface --script tests/test_shithead.gd --quit-after 600
```

`test_runtime.py` debe ejecutarse en un proceso separado: instala el paquete móvil
en una carpeta temporal, juega una partida completa, comprueba el historial y el
modelo rival, reentrena y verifica que otro arranque conserva el progreso.

Los créditos gráficos se incluyen en los assets de la APK, junto con la licencia
MIT del framework. Fuentes técnicas:
[Godot Android](https://docs.godotengine.org/en/stable/tutorials/platform/android/embedding_in_android_projects.html)
y [Chaquopy](https://chaquo.com/chaquopy/doc/current/android.html).

En 0.4.0: menú táctil ampliado, estadísticas, exportación local y selector Android de guardar/compartir; pausa al revelar una oculta antes de recoger. La APK de CI usa otro identificador y no sustituye la APK de distribución.
