# Juegos de cartas locales

[English](README.md) · **Español** · Juega a **Shithead** contra una IA que aprende en tu dispositivo. Elige la baraja francesa o española.

## Descargar y jugar · 0.5.2.1

<p align="center">
  <a href="https://github.com/TabErrans/local-card-games/releases/download/v0.5.2.1/Cartas-locales-0.5.2.1.apk"><img src="code/docs/images/play-android.svg" width="32%" alt="Android APK"></a>
  <a href="https://github.com/TabErrans/local-card-games/releases/download/v0.5.2.1/LocalCards-0.5.2.1-Windows-x64.zip"><img src="code/docs/images/play-windows.svg" width="32%" alt="Windows ZIP"></a>
  <a href="https://github.com/TabErrans/local-card-games/releases/download/v0.5.2.1/LocalCards-0.5.2.1-Linux-x64.zip"><img src="code/docs/images/play-linux.svg" width="32%" alt="Linux ZIP"></a>
</p>
<p align="center">
  <img src="code/docs/images/deal-en.gif" width="32%" alt="Barajar y repartir">
  <img src="code/docs/images/play-features-es.svg" width="32%" alt="Gratis · Sin anuncios · Sin cuenta · Sin rastreo · Sin conexión">
  <img src="code/docs/images/play-en.gif" width="32%" alt="Deslizar dos cincos para jugar">
</p>

[![Linux · Windows · Android](https://github.com/TabErrans/local-card-games/actions/workflows/ci.yml/badge.svg?branch=main&event=push)](https://github.com/TabErrans/local-card-games/actions/workflows/ci.yml)
[![CodeQL](https://github.com/TabErrans/local-card-games/actions/workflows/codeql.yml/badge.svg?branch=main)](https://github.com/TabErrans/local-card-games/actions/workflows/codeql.yml)
[![Dependabot Updates](https://github.com/TabErrans/local-card-games/actions/workflows/dynamic/dependabot/dependabot-updates/badge.svg?branch=main)](https://github.com/TabErrans/local-card-games/actions/workflows/dynamic/dependabot/dependabot-updates)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/TabErrans/local-card-games/badge)](https://scorecard.dev/viewer/?uri=github.com/TabErrans/local-card-games)
[![OpenSSF Best Practices](https://www.bestpractices.dev/projects/18932/badge)](https://www.bestpractices.dev/en/projects/18932/passing)
[![License: GPL-3.0](https://img.shields.io/badge/license-GPL--3.0-blue)](LICENSE)
[![VirusTotal Android 0/63](https://img.shields.io/badge/VirusTotal_Android-0%2F63-brightgreen)](https://www.virustotal.com/gui/file/c42e928b4fa10f4e8e1db0751cae9b34c46426ed2c80c979a4085360846480a8) [![VirusTotal Windows 0/62](https://img.shields.io/badge/VirusTotal_Windows-0%2F62-brightgreen)](https://www.virustotal.com/gui/file/dd08740b05f35cadc27344c072e80e13689bac1f161fe2c026eccb9992cb61c4) [![VirusTotal Linux 0/65](https://img.shields.io/badge/VirusTotal_Linux-0%2F65-brightgreen)](https://www.virustotal.com/gui/file/be17b6926689aef04b0c493aa4607e1314935182150ba71377b99c7f38754077)

[Progreso de la IA](code/docs/dashboard.md) · [Debates](https://github.com/TabErrans/local-card-games/discussions) · [Informar de un error](https://github.com/TabErrans/local-card-games/issues/new?template=bug.yml) · [Proponer una mejora](https://github.com/TabErrans/local-card-games/issues/new?template=feature.yml) · [Privacidad](PRIVACY.md) · [Verificar la APK](SECURITY.md#verify-the-official-android-app)

## Privacidad e instalación

La APK de Android no solicita permiso de acceso a Internet. Las partidas se guardan
en tu dispositivo y la IA adaptativa aprende allí mismo. Tú decides si exportas
y compartes tu historial.

La APK oficial está firmada digitalmente. Puedes [verificar la firma](SECURITY.md#verify-the-official-android-app),
[consultar el análisis de VirusTotal](https://www.virustotal.com/gui/file/c42e928b4fa10f4e8e1db0751cae9b34c46426ed2c80c979a4085360846480a8) o leer la [política de privacidad](PRIVACY.md).

### Instalar en Android 7.0 o posterior (ARM64)

1. Pulsa **Android** arriba y abre **Cartas-locales-0.5.2.1.apk** desde **Descargas**.
2. Como la APK se distribuye desde GitHub, Android puede pedir permiso para instalarla.
   Si aparece el aviso, pulsa **Ajustes**, permite temporalmente la instalación desde
   el navegador o gestor de archivos que usaste y vuelve a la instalación. En Android 7,
   la opción se llama **Orígenes desconocidos**. Mantén Play Protect activado.
3. Pulsa **Instalar** o **Actualizar**. Si ya juegas, conserva la aplicación instalada
   para mantener tus partidas y el aprendizaje de la IA.
4. Si concediste el permiso, vuelve a desactivarlo en **Ajustes**. Abre **Cartas locales** y elige tu idioma.

### Windows y Linux (x64)

Extrae todo el ZIP y abre la carpeta `LocalCards`.
Haz doble clic en **Play.cmd** en Windows o **Play** en Linux. Elige el idioma
y pulsa **Instalar**. El mismo botón abre el juego en las siguientes partidas.
Necesitas Python 3.11 o posterior e Internet para instalar las dependencias que falten.
Si Linux no permite abrir el archivo, ejecuta `chmod +x Play && ./Play` en esa carpeta.

[Todos los archivos y sumas de verificación](https://github.com/TabErrans/local-card-games/releases/tag/v0.5.2.1) · [Actualizar sin perder partidas](code/docs/updates.es.md) · [Compilar una APK](code/android/README.es.md)

**Juegos experimentales:** Brisca queda como prototipo para experimentar con agentes
y ampliarlo en el futuro, fuera del juego principal soportado. Incluye motor de
reglas, reproducción entre agentes aleatorios y un prototipo neuronal separado.
La reproducción no representa una partida entre dos redes neuronales.

<details>
<summary>Captura del juego</summary>

<img src="code/docs/images/mobile-game.png" alt="Partida de Shithead en vertical" width="300">

</details>

## Novedades de 0.5.2.1

El mazo se baraja y reparte al iniciar una partida. Arrastra una carta de la mano
sobre una visible para intercambiarlas durante la preparación. Desliza una carta
hacia arriba para jugarla o selecciona varias del mismo valor y desliza una de ellas.
La mesa explica quién recoge o quema el montón y a quién le toca jugar.
Consulta la versión instalada al final del menú de Shithead.

La IA viene entrenada. Tus partidas se guardan localmente, con un límite de
almacenamiento configurable. En **Menú** puedes ver estadísticas y exportar el
historial; tú decides si compartes el archivo y con quién.

El código está en `code/`. [Instalación y pruebas](code/docs/ci.es.md) ·
[Actualizaciones](code/docs/updates.es.md) ·
[Exportar partidas](code/docs/history-transfer.es.md) ·
[Créditos](code/interface/CREDITS.es.md).

## Jugadores neuronales locales

**Dificultades de Shithead** · Fácil usa Base, Medio usa Estratega y Difícil usa
Maestro. **Adaptativo es el modo predeterminado** y aprende localmente a partir de Maestro.

### De Estratega a Maestro con 91 partidas contra una persona

Entrenamos a Estratega con **91 partidas contra una persona** (71 en Adaptativo
y 20 en Fácil). Las jugadas de ambos participantes aportaron 7.725 ejemplos.
Maestro conserva la arquitectura de Estratega y usa los pesos aprendidos.

En 1.000 repartos nuevos, jugando dos veces cada uno e intercambiando los
asientos, **Maestro ganó 216 partidas más que Estratega**. Ganó el 59,03 % de
las 1.196 partidas con vencedor y el 35,30 % del total.

![Maestro ganó 706 partidas y Estratega 490. Hubo 803 empates y una partida sin terminar.](code/docs/images/maestro-es.svg)

Con un punto por victoria y medio por empate, Maestro obtuvo el **55,40 %**
de los puntos en las 1.999 partidas terminadas. La prueba usó la baraja francesa,
la variante clásica y el tres transparente. Cada actualización de Adaptativo
se evalúa por su error de predicción. Su rendimiento puede variar.

[Modelos y entrenamiento](code/docs/models.es.md#maestro-v1) · [Resultados y prueba reproducible](code/docs/maestro.md)

<details>
<summary>Exportar tu historial</summary>

![Export history](code/docs/images/history-export-es.png)

Ventana de PC con datos de ejemplo. Android también ofrece **Compartir…**.

</details>

## Experimento de aprendizaje y aportación de partidas

**Hipótesis:** ¿continuar entrenando la MLP sencilla de Estratega con partidas humanas acumuladas
mejora su juego en Shithead frente a sus pesos iniciales congelados? Es una
pregunta abierta, no una mejora garantizada. Adaptativo actualiza los pesos del
mismo modelo 78 → 32 → 1; los historiales son sus datos de entrenamiento.

En móvil se mantiene el aprendizaje ligero con todas las partidas elegibles
acumuladas. Se aceptan pesos distintos si su MSE de validación no supera en más
del 3 % al de los últimos pesos aceptados; en caso contrario se conservan estos.
Eso **no** garantiza la mejor tasa histórica de victorias. Rechazar una
actualización tampoco identifica partidas malas ni las excluye automáticamente.

Con suficientes historiales (por ejemplo 500–1.000 partidas), planteamos análisis
separados en PC: validación cruzada agrupando partidas completas, entrenamientos
repetidos desde los mismos pesos y evaluación con repartos reservados, rivales
fijos y posiciones alternadas. Los historiales de varios voluntarios aportarían
variedad. Se podrá estudiar el efecto de incluir o excluir grupos, conservando
los registros y etiquetando exclusiones sin borrar partidas. Son herramientas
futuras de investigación, no trabajo adicional que ejecute el móvil.

Para contribuir: **Menú → Exportar historial → Guardar copia…**, o **Compartir…**
en Android. Revisa el archivo y abre una [incidencia en GitHub](https://github.com/TabErrans/local-card-games/issues/new?template=history.yml)
con título “Training history contribution”, adjuntando el JSON dentro de un ZIP
e indicando que permites usarlo para entrenar y evaluar este proyecto. Es
voluntario y manual. Incluye jugadas, resultados, fechas e identificadores de
pesos; publicar en GitHub vincula la aportación a tu cuenta, por lo que no
prometemos anonimato completo. [Guía de exportación](code/docs/history-transfer.es.md).

El experimento actual usa únicamente la MLP sencilla de Estratega. Las [lecturas y posibles pruebas futuras en PC](code/docs/models.es.md#lecturas-para-futuras-pruebas-en-pc) quedan separadas del juego implementado.

## Licencia

Copyright © 2026 Brian Herreño. El código original del proyecto se publica bajo
[GNU GPL v3.0](LICENSE) (`GPL-3.0-only`). El código y las ilustraciones de terceros
conservan sus propias licencias; consulta [NOTICE](NOTICE).
