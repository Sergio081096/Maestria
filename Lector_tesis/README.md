# Escuchar la tesis

## Iniciar, consultar y detener

Desde cualquier terminal, sin cambiar de carpeta:

```bash
python3 /home/sergio/Maestria/Lector_tesis/control.py iniciar
python3 /home/sergio/Maestria/Lector_tesis/control.py estado
python3 /home/sergio/Maestria/Lector_tesis/control.py detener
```

El comando `iniciar` lo deja activo en segundo plano, incluso al cerrar esa terminal. `detener` termina únicamente el servidor registrado de este lector, sin borrar avance ni audios. No arranca al encender la computadora: vuelve a ejecutar `iniciar`. Para actualizar el texto o el código, ejecuta `detener` y luego `iniciar`.

Abre **http://127.0.0.1:8765** y pulsa **Escuchar página**. Cambiar de voz, velocidad, capítulo o número de página se hace desde el lector. Si el puerto está ocupado por otro programa, puedes iniciar con `--puerto 8766` y abrir esa dirección.

También puedes ejecutarlo en primer plano desde la carpeta de la tesis:

```bash
python3 Lector_tesis/servidor.py
```

En este modo debes mantener esa terminal abierta y usar Ctrl+C para detenerlo. El comando de control no administra procesos iniciados directamente de esta forma.

## Escuchar viendo el PDF

El lector utiliza **todas las páginas del PDF**, incluida su portada, índices, capítulos, apéndice y referencias. Elige un capítulo o escribe el número de página del PDF. También se indica la numeración impresa para distinguirla: por ejemplo, la página 14 del PDF corresponde a la página impresa 1.

La configuración inicial se detiene al terminar **cada página**, manteniéndola visible para observar imágenes y tablas. Puedes cambiar a bloques de dos o cinco páginas, o continuar hasta pausar. Los botones Anterior y Siguiente cambian la página visible y la que se narrará, deteniendo el audio anterior. Repetir empieza esa página desde el principio; la barra de audio permite desplazarte dentro de ella. El avance por páginas se guarda en este navegador. El avance del modo antiguo se traslada al inicio del capítulo correspondiente.

Al comenzar a sonar una página con Andrea o la voz local, se prepara en segundo plano la siguiente página que contiene texto, con la misma voz. El audio queda guardado para que el cambio de página sea más rápido; si avanzas antes de que termine de generarse, se espera la generación en curso sin repetirla. Esta precarga no cambia de página ni reproduce audio por sí sola. Las voces del navegador no utilizan esta caché.

La vista **Página completa** muestra una reproducción de la página original del PDF, con todas sus figuras y tablas, y permite ampliarla. La vista **PDF seleccionable** abre esa misma página como PDF dentro del lector para seleccionar texto o utilizar el zoom del navegador. Puedes abrir el PDF completo con su enlace. El visor y el audio utilizan una copia del mismo PDF identificada por SHA-256; reinicia el servidor después de recompilar la tesis.

## Voces

**Andrea**, español de Ecuador (`es-EC-AndreaNeural`), es la opción inicial. Utiliza `edge-tts` del entorno existente en `/home/sergio/voz-familiar/.venv/bin/python`. Necesita internet para generar cada página nueva y envía su texto al servicio de voz de Microsoft. Los audios MP3 se guardan en la caché del usuario para repetirlos sin otra solicitud. No se utiliza una clave de OpenAI. Si el entorno cambia de ubicación, el servidor admite `--python-voz /ruta/al/python` en el modo de primer plano. Ese entorno también contiene `pypdf`, utilizado para identificar páginas y elementos del documento.

La voz local utiliza `espeak-ng` con español latinoamericano y funciona sin internet; su sonido es mecánico. Si tu navegador tiene otras voces en español, también aparecen en el selector. Algunas voces del navegador utilizan sus propios servicios.

El texto hablado se extrae de cada página del PDF al iniciar el servidor, utilizando Poppler y `pypdf`. Se eliminan encabezados, pies de página, números de citas enlazadas y pies de figuras y tablas. La numeración de secciones se elimina utilizando sus destinos en el PDF; se conservan sus títulos y las cifras del cuerpo del texto. Las ilustraciones y tablas permanecen completas en pantalla, sin narrar automáticamente sus gráficos o filas de celdas. Las fórmulas y bloques de código pueden pronunciarse de forma imperfecta; consulta su representación visual. No se modifican los archivos de la tesis. La transcripción de cada página está disponible en «Texto que se está narrando».

El servidor escucha solo en la computadora local. Los audios se conservan bajo `~/.cache/lector-tesis/audio-v2/` (o el directorio indicado por `XDG_CACHE_HOME`); las páginas visuales se generan en una carpeta de caché identificada por la huella del PDF. El registro de ejecución está en `~/.cache/lector-tesis/servidor.log`. Los programas de Poppler necesarios son `pdftotext`, `pdftoppm` y `pdfseparate`, disponibles en el equipo. No realiza consultas a modelos de lenguaje. El lector ayuda a seguir la lectura; no sustituye la revisión del PDF técnico.
