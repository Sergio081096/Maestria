# Revisión personal breve de la campaña vigente

Abre [revision.html](revision.html) en tu navegador. No necesita servidor, conexión, modelos ni ejecutar el experimento.

**Estado:** revisión personal completada el 29 de noviembre de 2026 (Ciudad de México): [resumen](revision_autor_20261129/resumen.json), [decisiones por ejecución](revision_autor_20261129/decisiones.csv) y [registro original](revision_autor_20261129/registro_original.json). Coinciden las 24 decisiones iniciales y finales con los dictámenes anteriores: 23 planes cumplen y un rechazo es adecuado. El autor pidió ignorar los motivos breves; se conservan únicamente en el registro original, sin interpretarlos ni usarlos como fundamento. El alcance se incorporó a metodología, discusión y apéndice, sin cambiar métricas.

1. Escribe tu nombre y lee las condiciones de evaluación una vez.
2. Para cada respuesta, compara la orden, las subtareas y el plan completo. Elige tu decisión y escribe un motivo breve. Si no puedes comprobar una condición, registra «No puedo determinar».
3. Pulsa **Guardar decisión**. Después se muestra el dictamen anterior para contrastarlo. La primera valoración se conserva si corriges la decisión.
4. Al terminar, pulsa **Descargar registro JSON**. También puedes descargar una revisión parcial y reanudarla con el selector de archivo. Conserva la descarga: el almacenamiento del navegador puede borrarse o no estar disponible para archivos locales.

La revisión comprende **24 respuestas individuales**: 12 de 7B principal en familias distintas, 4 de 3B/GPT principal, 6 de composición, un plan 7B de LIM-033 y un rechazo GPT de límites. Son 24 decisiones y no 24 grupos completos. La selección aleatoria usa semilla 20261129, sin filtrar por el dictamen previo; LIM-033 se incluye deliberadamente por su condición de ruta. Las respuestas técnicas sin plan y las aclaraciones quedan fuera de esta muestra.

[muestra.json](muestra.json) conserva la selección, las salidas, los dictámenes de comparación y las huellas SHA-256 de sus fuentes. La interfaz oculta la comparación hasta guardar la primera decisión; no es un estudio ciego formal. [preparar.py](preparar.py) documenta cómo se generó y se niega a sobrescribirla. La fuente GPT es la campaña del prompt personalizado v1.9 sin recuperación. La hoja antigua del directorio superior se conserva separada.

## Registrar la revisión terminada

Desde este directorio, indicando la ubicación real del archivo descargado:

```bash
python3 importar.py /ruta/al/registro/revision_personal_v19.json --salida revision_completada
```

Añade `--ignorar-motivos` para excluir las notas del CSV y conservarlas solo en el registro original. Esta opción se utilizó en la revisión entregada, por indicación del autor. La comparación utiliza exclusivamente las decisiones.

[importar.py](importar.py) verifica identidad de la muestra, ejecuciones, decisiones, fechas, nombres, motivos y huellas de las fuentes. Conserva el registro original y genera un CSV y un resumen. Se niega a sobrescribir una salida existente. El nombre es una declaración del revisor, no una firma digital autenticada.

Si hay discrepancias o casos no determinables, hay que resolverlos con su evidencia y revisar el efecto sobre las cifras antes de cerrar el punto. El programa no modifica el experimento ni la tesis.

## Alcance que puede declararse en la tesis

Al completar la revisión y resolver los desacuerdos se puede documentar una **auditoría personal por muestreo**, con fecha, selección, número revisado, coincidencias y correcciones. No se puede afirmar que las 4500 ejecuciones fueron revisadas personalmente. Tampoco es una segunda revisión independiente ni una estimación representativa del error del evaluador. Coincidir en las 12 respuestas de 7B principal no certifica su 100 % global.

La sección metodológica mantiene la procedencia asistida de los dictámenes no revisados. El texto incorporado utiliza los resultados reales del registro personal. Generar esta herramienta por sí solo no registra ninguna aprobación humana.
