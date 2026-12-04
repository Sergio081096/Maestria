# Revisión personal de los dictámenes

La **campaña vigente con el prompt personalizado v1.9** cuenta con una [revisión personal de 24 respuestas](rapida_v19/revision_autor_20261129/resumen.json), completada el 29 de noviembre de 2026 (Ciudad de México). Las 24 decisiones iniciales y finales coinciden con la consolidación. Las notas breves se excluyeron de la comparación por indicación del autor. La aprobación solo abarca esas ejecuciones y no se extiende a sus grupos ni al conjunto completo. Se conserva la [interfaz de revisión](rapida_v19/revision.html) con sus [instrucciones](rapida_v19/README.md).

## Hoja histórica de la selección con recuperación

[La hoja de revisión](revision_autor.csv) contiene los 979 grupos que representan los 4 500 resultados de la selección consolidada. Conserva identificadores, modelos, dictámenes propuestos, evidencia y procedencia. **No registra aprobaciones humanas por el hecho de generar esta hoja.**

Para revisar un grupo, se consultan la orden, el contexto, los objetivos y el plan en [el explorador original](../../Qwen2.5-7B/reports/analisis_final_20261109/Resultados_experimento_final.html). Los identificadores `case_id` y `run_ids` vinculan la hoja con las respuestas. La misma evaluación solo puede aplicarse a los miembros que ya comparten el grupo de salida y contexto.

Los campos terminados en `_autor` permiten registrar conformidad o cambio de dictamen, nombre, fecha y fundamento de la revisión personal. Se conserva el dictamen propuesto en sus columnas originales. Una confirmación por bloques o por casos también debe identificar exactamente su alcance; no se extiende a grupos que no se han revisado. La adecuación de aclaraciones permanece fuera del alcance actual del experimento.

[El manifiesto](manifest_revision.json) identifica la fuente mediante SHA-256. No se modifica el CSV original, el reporte experimental ni las métricas de la tesis. Si una revisión cambia un dictamen, se requiere identificar su efecto y recalcular las métricas afectadas antes de actualizar los resultados.

[El programa de preparación](preparar_revision.py) se niega a sobrescribir una hoja existente para conservar las revisiones incorporadas. La hoja preparada utiliza la selección con recuperación; la política al primer intento sigue conservando el fallo original de cuota.
